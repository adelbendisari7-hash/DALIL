"""Avis vérifiés « pièce trouvée » sur la fiche d'un magasin (28/11/2026).

Un retour « pièce trouvée » ou « pas trouvée » n'est montré comme avis vérifié que si le même client (empreinte HMAC
de l'adresse IP, jamais l'adresse) a d'abord appelé le magasin ou lui a écrit sur WhatsApp depuis DALIL, dans les 30
jours qui précèdent ; pour les contacts plus anciens, sans empreinte, le même diagnostic suffit. Un avis par client et
par jour, comme pour le score. Rien de personnel n'est affiché : la pièce, le modèle de la voiture et la date.
Les commentaires libres ne sont jamais publiés (ils servent à l'entraînement, après relecture).
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import ContactEvent, DiagnosisSession, Feedback, PartCategory, VehicleVariant
from ..security import client_key, same_address

WINDOW = timedelta(days=30)
RECENT = 5


ALGIERS = timezone(timedelta(hours=1))   # dates affichées à l'heure de l'Algérie (UTC+1 toute l'année)


def _aware(d: datetime) -> datetime:
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _day(d: datetime) -> str:
    """Jour de l'avis en Algérie : juste après minuit, ce n'est plus « hier » comme en heure universelle."""
    return _aware(d).astimezone(ALGIERS).date().isoformat()


def verified_by_shop(db: Session, shop_ids: list[int]) -> dict[int, list[Feedback]]:
    """Retours vérifiés de chaque magasin, du plus récent au plus ancien, un par client et par jour."""
    fbs = list(db.scalars(select(Feedback).where(Feedback.shop_id.in_(shop_ids), Feedback.part_found.is_not(None))
                          .order_by(Feedback.created_at.desc(), Feedback.id.desc())))
    if not fbs:
        return {}
    by_client: dict[tuple[int, str], list[datetime]] = {}
    by_session: dict[tuple[int, int], list[datetime]] = {}
    contacts = db.execute(select(ContactEvent.shop_id, ContactEvent.client_hash, ContactEvent.session_id, ContactEvent.created_at)
                          .where(ContactEvent.shop_id.in_({f.shop_id for f in fbs})))
    for sid, client, session, created in contacts:
        if client:
            by_client.setdefault((sid, client_key(client)), []).append(_aware(created))
        if session:
            by_session.setdefault((sid, session), []).append(_aware(created))

    def contacted_before(times: list[datetime], at: datetime) -> bool:
        return any(at - WINDOW <= t <= at for t in times)

    out: dict[int, list[Feedback]] = {}
    seen = set()
    for f in fbs:
        at = _aware(f.created_at)
        ok = (f.client_hash and contacted_before(by_client.get((f.shop_id, client_key(f.client_hash)), []), at)) or \
             (f.session_id and contacted_before(by_session.get((f.shop_id, f.session_id), []), at))
        if not ok:
            continue
        voter = (f.shop_id, same_address(f.client_hash) or f"session:{f.session_id}", at.date())
        if voter in seen:
            continue
        seen.add(voter)
        out.setdefault(f.shop_id, []).append(f)
    return out


def verified_feedback(db: Session, shop_id: int) -> list[Feedback]:
    return verified_by_shop(db, [shop_id]).get(shop_id, [])


def verified_counts(db: Session, shop_ids: list[int]) -> dict[tuple[int, bool], int]:
    """(magasin, pièce trouvée ou non) -> nombre de retours vérifiés : ce que lit le score (section 6.4)."""
    return dict(Counter((sid, bool(f.part_found)) for sid, fbs in verified_by_shop(db, shop_ids).items() for f in fbs))


def reviews(db: Session, shop_id: int) -> dict:
    fbs = verified_feedback(db, shop_id)
    found = [f for f in fbs if f.part_found]
    recent = []
    for f in found[:RECENT]:
        cat = db.get(PartCategory, f.category_id) if f.category_id else None
        vehicle = None
        if f.session_id:
            sess = db.get(DiagnosisSession, f.session_id)
            v = db.get(VehicleVariant, sess.variant_id) if sess and sess.variant_id else None
            vehicle = f"{v.model.brand.name} {v.model.name}" if v else None
        recent.append({"part": cat.name_fr if cat else None, "vehicle": vehicle, "date": _day(f.created_at)})
    return {"found": len(found), "not_found": len(fbs) - len(found), "recent": recent,
            "since": _day(fbs[-1].created_at) if fbs else None}
