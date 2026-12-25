"""Notes en étoiles et avis sur les magasins, casses et garages (05/12/2026).

- Un avis par compte et par magasin (1 à 5 étoiles, accueil du vendeur facultatif, texte facultatif), modifiable.
- « Avis vérifié » : le client a vraiment eu affaire au magasin. Appel ou WhatsApp depuis DALIL sur cet appareil
  (empreinte, 6 mois), réponse du magasin à une de ses demandes, pièce mise de côté chez lui, passage noté au carnet.
- Le texte est nettoyé : numéros de téléphone, adresses e-mail et liens retirés (pas de publicité, pas de données
  personnelles). Un gérant ou un employé ne note pas son propre magasin.
- Dans le classement des magasins, la note compte un peu, et seulement à partir de MIN_VERIFIED avis vérifiés
  (décision de l'utilisateur du 05/12/2026) : un seul avis ne fait ni monter ni couler un magasin.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..security import client_key
from ..models import (ContactEvent, MaintenanceVisit, PartHold, PartRequest, RequestResponse, ShopRating, User,
                      UserVehicle)

MIN_VERIFIED = 3            # avis vérifiés nécessaires pour que la note compte dans le classement
CONTACT_WINDOW = timedelta(days=180)
MAX_PER_DAY = 10            # avis donnés ou modifiés par compte et par jour
MAX_TEXT = 500

_LINK = re.compile(r"(?i)\b(?:https?://|www\.)\S+|\b[\w.-]+\.(?:com|net|org|dz|fr|io|xyz|info|link|ru|cn)\b\S*")
_PHONE = re.compile(r"(?:\+|00)?\d[\d\s.\-]{7,}\d")
_EMAIL = re.compile(r"\S+@\S+")


def clean_text(raw: str | None) -> str | None:
    """Texte d'un avis ou d'une réponse : sans téléphone, e-mail, lien ni balise ; espaces resserrés."""
    if raw is None:
        return None
    text = str(raw)[:MAX_TEXT]
    for pattern in (_EMAIL, _LINK, _PHONE):
        text = pattern.sub("", text)
    text = " ".join(text.replace("<", "").replace(">", "").split())
    return text or None


ALGIERS = timezone(timedelta(hours=1))   # dates affichées à l'heure de l'Algérie


def _aware(d: datetime | None) -> datetime | None:
    return d if d is None or d.tzinfo else d.replace(tzinfo=timezone.utc)


def _day(d: datetime) -> str:
    return _aware(d).astimezone(ALGIERS).date().isoformat()


def had_contact(db: Session, shop_id: int, user: User, client_hash: str | None) -> bool:
    """Le client a-t-il vraiment eu affaire à ce magasin ?"""
    since = datetime.now(timezone.utc) - CONTACT_WINDOW
    if client_hash:   # même appareil : son adresse a pu changer, et d'autres clients peuvent avoir la même
        seen = db.scalars(select(ContactEvent.client_hash).where(ContactEvent.shop_id == shop_id, ContactEvent.created_at >= since))
        if client_key(client_hash) in {client_key(h) for h in seen if h}:
            return True
    if db.scalar(select(RequestResponse.shop_id).join(PartRequest, PartRequest.id == RequestResponse.request_id).where(
            RequestResponse.shop_id == shop_id, PartRequest.user_id == user.id,
            RequestResponse.responded_at.is_not(None)).limit(1)):
        return True
    if db.scalar(select(PartHold.id).where(PartHold.shop_id == shop_id, PartHold.user_id == user.id).limit(1)):
        return True
    return bool(db.scalar(select(MaintenanceVisit.id).join(UserVehicle, UserVehicle.id == MaintenanceVisit.user_vehicle_id)
                          .where(MaintenanceVisit.shop_id == shop_id, UserVehicle.user_id == user.id).limit(1)))


def given_today(db: Session, user_id: int) -> int:
    start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    return db.scalar(select(func.count()).select_from(ShopRating).where(
        ShopRating.user_id == user_id, ShopRating.updated_at >= start)) or 0


def _author(db: Session, r: ShopRating) -> str:
    """Prénom seulement (jamais le nom ni le numéro)."""
    u = db.get(User, r.user_id)
    first = (u.first_name or (u.name or "").split(" ")[0]).strip() if u else ""
    return first or "Client DALIL"


def rating_out(db: Session, r: ShopRating, mine: bool = False, staff: bool = False) -> dict:
    out = {"id": r.id, "stars": r.stars, "welcome": r.welcome, "comment": r.comment, "verified": r.verified,
           "author": _author(db, r), "date": _day(r.updated_at),
           "reply": r.reply, "reply_date": _day(r.reply_at) if r.reply_at else None, "mine": mine}
    if staff:   # équipe du magasin et administrateur : état de la modération
        out.update(reported=r.reported_at is not None, report_reason=r.report_reason,
                   hidden=r.hidden_at is not None, hidden_reason=r.hidden_reason)
    return out


def summary(db: Session, shop_id: int) -> dict:
    """Moyenne, nombre d'avis, avis vérifiés, répartition des étoiles et accueil moyen (avis visibles seulement)."""
    rows = list(db.execute(select(ShopRating.stars, ShopRating.welcome, ShopRating.verified).where(
        ShopRating.shop_id == shop_id, ShopRating.hidden_at.is_(None))))
    dist = {str(i): 0 for i in range(1, 6)}
    for stars, _, _ in rows:
        dist[str(stars)] += 1
    welcomes = [w for _, w, _ in rows if w]
    return {"avg": round(sum(s for s, _, _ in rows) / len(rows), 1) if rows else None, "count": len(rows),
            "verified": sum(1 for *_, v in rows if v), "distribution": dist,
            "welcome_avg": round(sum(welcomes) / len(welcomes), 1) if welcomes else None}


def summaries(db: Session, shop_ids: list[int]) -> dict[int, dict]:
    """Pour les listes : moyenne et nombre d'avis visibles de chaque magasin, en une requête."""
    if not shop_ids:
        return {}
    rows = db.execute(select(ShopRating.shop_id, func.avg(ShopRating.stars), func.count()).where(
        ShopRating.shop_id.in_(shop_ids), ShopRating.hidden_at.is_(None)).group_by(ShopRating.shop_id))
    return {sid: {"avg": round(float(avg), 1), "count": n} for sid, avg, n in rows}


def verified_stats(db: Session, shop_ids: list[int]) -> dict[int, tuple[float, int]]:
    """Pour le classement : (moyenne, nombre) des avis vérifiés et visibles."""
    if not shop_ids:
        return {}
    rows = db.execute(select(ShopRating.shop_id, func.avg(ShopRating.stars), func.count()).where(
        ShopRating.shop_id.in_(shop_ids), ShopRating.hidden_at.is_(None), ShopRating.verified.is_(True))
        .group_by(ShopRating.shop_id))
    return {sid: (float(avg), n) for sid, avg, n in rows}
