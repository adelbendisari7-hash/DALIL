"""Notifications envoyées par DALIL (Web Push), dans la langue du client.

Le téléphone s'abonne depuis « Mon compte » ; DALIL envoie alors, même application fermée :
- tout de suite : un magasin a la pièce demandée, une pièce est gardée ou refusée ; côté magasin, nouvelle demande
  ou pièce à mettre de côté ;
- une fois par jour (`python -m app.notifications`) : papiers qui finissent (30, 7 et 1 jours, puis expirés),
  entretien à faire, baisse de prix d'une pièce suivie. Chaque rappel part une seule fois (`NotificationSent`).

Fournisseurs : « console » garde les messages en mémoire (tests, développement) ; « webpush » envoie vraiment
(clés VAPID de la configuration, https obligatoire). Un abonnement refusé par le service d'envoi (404, 410) est
supprimé. Les envois réels partent dans un fil à part : une réponse de l'API n'attend jamais un service d'envoi.
"""
from __future__ import annotations

import json
from urllib.parse import urlsplit
import logging
import threading
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..config import get_settings
from ..models import NotificationSent, PushSubscription, User  # noqa: F401  (NotificationSent : relu par app.notifications)

log = logging.getLogger("dalil.push")

# kind -> langue -> (titre, texte) ; les valeurs entre accolades sont remplies à l'envoi
MESSAGES: dict[str, dict[str, tuple[str, str]]] = {
    "request.answer": {"fr": ("Un magasin a votre pièce", "{shop} a {part}{price}."),
                       "ar": ("محل لديه قطعتك", "{shop} لديه {part}{price}.")},
    "hold.confirmed": {"fr": ("Pièce gardée pour vous", "{shop} vous garde « {title} » jusqu'à {until}. Code de retrait {code}."),
                       "ar": ("القطعة محجوزة لك", "{shop} يحجز لك « {title} » حتى {until}. رمز الاستلام {code}.")},
    "hold.refused": {"fr": ("Pièce pas disponible", "{shop} ne peut pas vous garder « {title} »."),
                     "ar": ("القطعة غير متوفرة", "{shop} لا يستطيع حجز « {title} » لك.")},
    "hold.new": {"fr": ("Pièce à mettre de côté", "{client} vous demande de garder « {title} » jusqu'à {until}."),
                 "ar": ("قطعة للحجز", "{client} يطلب منك حجز « {title} » حتى {until}.")},
    "rating.new": {"fr": ("Nouvel avis", "{shop} : {stars} étoile(s). Vous pouvez répondre dans votre espace."),
                   "ar": ("تقييم جديد", "{shop}: {stars} نجمة (نجوم). يمكنك الرد من فضائك.")},
    "request.new": {"fr": ("Nouvelle demande", "Un client cherche : {part}{vehicle}."),
                    "ar": ("طلب جديد", "زبون يبحث عن: {part}{vehicle}.")},
    "papers.soon": {"fr": ("{doc} : plus que {n} jour(s)", "{car} : valable jusqu'au {date}. Pensez à le renouveler."),
                    "ar": ("{doc}: بقي {n} يوم (أيام)", "{car}: صالح حتى {date}. فكّر في تجديده.")},
    "papers.expired": {"fr": ("{doc} expiré", "{car} : il n'est plus valable depuis le {date}."),
                       "ar": ("{doc} منتهي الصلاحية", "{car}: لم يعد صالحًا منذ {date}.")},
    "maintenance.due": {"fr": ("Entretien à faire", "{car} : {items}."),
                        "ar": ("صيانة يجب القيام بها", "{car}: {items}.")},
    "price.drop": {"fr": ("Baisse de prix", "{part} : {price} DA chez {shop}."),
                   "ar": ("انخفاض السعر", "{part}: {price} دج عند {shop}.")},
    "security.alert": {"fr": ("Alerte de sécurité", "{label} : {count} dans la dernière heure. Voir Admin > Sécurité."),
                       "ar": ("تنبيه أمني", "{label}: {count} في الساعة الأخيرة. انظر الإدارة > الأمان.")},
    "opinion.new": {"fr": ("Avis demandé", "Un automobiliste demande votre avis sur un diagnostic : {vehicle}."),
                    "ar": ("طلب رأي", "سائق يطلب رأيك في تشخيص: {vehicle}.")},
    "opinion.answered": {"fr": ("Un mécanicien a répondu", "Son avis sur votre diagnostic vous attend."),
                         "ar": ("ردّ ميكانيكي", "رأيه في تشخيصك في انتظارك.")},
    "season.tip": {"fr": ("{title}", "{body}"), "ar": ("{title}", "{body}")},
    "test": {"fr": ("DALIL", "Les notifications fonctionnent sur ce téléphone."),
             "ar": ("دليل", "الإشعارات تعمل على هذا الهاتف.")},
}


class ConsolePush:
    """Messages gardés en mémoire à la place d'un envoi (tests et développement)."""
    sent: list[dict] = []


# Services d'envoi des navigateurs. Le serveur envoie des requêtes à l'adresse d'abonnement : n'importe quelle adresse
# permettrait de lui faire appeler une machine interne (SSRF). Seuls ces services sont acceptés.
PUSH_HOSTS = ("fcm.googleapis.com", "android.googleapis.com", "updates.push.services.mozilla.com", "push.apple.com",
              "notify.windows.com")


def push_host_ok(endpoint: str) -> bool:
    try:
        u = urlsplit(endpoint)
        port = u.port
    except ValueError:
        return False
    host = (u.hostname or "").lower()
    return u.scheme == "https" and port in (None, 443) and any(host == h or host.endswith("." + h) for h in PUSH_HOSTS)


def enabled() -> bool:
    s = get_settings()
    return s.push_provider == "console" or bool(s.push_vapid_public_key and s.push_vapid_private_key and s.push_subject)


def public_key() -> str | None:
    s = get_settings()
    return s.push_vapid_public_key or None


def render(kind: str, lang: str, **values) -> tuple[str, str]:
    """Titre et texte dans la langue du client ; les noms (pièces, papiers) sont traduits pour l'arabe."""
    from .translation import translate
    lang = "ar" if lang == "ar" else "fr"
    if lang == "ar":
        values = {k: translate(v) if isinstance(v, str) else v for k, v in values.items()}
    title, body = MESSAGES[kind][lang]
    return title.format(**values), body.format(**values)


def once(db: Session, user_id: int, key: str) -> bool:
    """Vrai la première fois seulement pour ce client et cette clé (le rappel est alors noté comme envoyé)."""
    if db.scalar(select(NotificationSent.id).where(NotificationSent.user_id == user_id, NotificationSent.key == key)):
        return False
    try:
        with db.begin_nested():
            db.add(NotificationSent(user_id=user_id, key=key))
    except IntegrityError:
        return False
    return True


def notify(db: Session, user_ids, kind: str, url: str = "/", wait: bool = False, **values) -> int:
    """Envoie la notification `kind` à chaque téléphone abonné de ces clients. Renvoie le nombre de téléphones.
    `wait` : envoyer avant de rendre la main (commande quotidienne), sinon dans un fil à part (API)."""
    ids = sorted({u for u in user_ids if u})
    if not ids or not enabled():
        return 0
    subs = list(db.scalars(select(PushSubscription).where(PushSubscription.user_id.in_(ids))))
    if not subs:
        return 0
    langs = {u.id: u.lang for u in db.scalars(select(User).where(User.id.in_(ids)))}
    jobs = []
    for sub in subs:
        title, body = render(kind, langs.get(sub.user_id, "fr"), **values)
        payload = {"title": title, "body": body, "url": url, "tag": kind}
        if get_settings().push_provider == "console":
            ConsolePush.sent.append({"user_id": sub.user_id, "kind": kind, **payload})
        else:
            jobs.append((sub.id, sub.endpoint, sub.p256dh, sub.auth, json.dumps(payload, ensure_ascii=False)))
    if jobs and wait:
        deliver_now(jobs)
    elif jobs:
        threading.Thread(target=_deliver, args=(jobs,), daemon=True).start()
    return len(subs)


def deliver_now(jobs: list[tuple]) -> None:
    """Envoi réel (dans le fil de l'appelant) : utilisé par le fil d'envoi et par la commande quotidienne."""
    from pywebpush import WebPushException, webpush

    from ..db import SessionLocal
    s = get_settings()
    gone, ok = [], []
    for sub_id, endpoint, p256dh, auth, data in jobs:
        if not push_host_ok(endpoint):   # abonnement enregistré avant la liste des services : jamais appelé
            gone.append(sub_id)
            continue
        try:
            webpush({"endpoint": endpoint, "keys": {"p256dh": p256dh, "auth": auth}}, data,
                    vapid_private_key=s.push_vapid_private_key, vapid_claims={"sub": s.push_subject}, ttl=24 * 3600,
                    timeout=10)
            ok.append(sub_id)
        except WebPushException as e:
            status = getattr(e.response, "status_code", None)
            if status in (404, 410):
                gone.append(sub_id)
            log.warning("Notification refusée (%s) pour l'abonnement %s", status, sub_id)
        except Exception:   # réseau : on réessaiera au prochain envoi
            log.exception("Notification non envoyée à l'abonnement %s", sub_id)
    with SessionLocal() as db:
        for sid in gone:
            sub = db.get(PushSubscription, sid)
            if sub:
                db.delete(sub)
        now = datetime.now(timezone.utc)
        for sid in ok:
            sub = db.get(PushSubscription, sid)
            if sub:
                sub.last_ok_at = now
        db.commit()


def _deliver(jobs: list[tuple]) -> None:
    try:
        deliver_now(jobs)
    except Exception:
        log.exception("Envoi des notifications interrompu")
