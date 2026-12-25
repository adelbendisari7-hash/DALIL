"""Deuxième avis d'un mécanicien sur un diagnostic (05/12/2026).

Le client (avec un compte) envoie un diagnostic qu'il a fait. Les mécaniciens de sa wilaya le voient, sans rien savoir
de lui (seulement ceux dont le garage est vérifié par l'équipe : se déclarer mécanicien ne suffit pas) : le texte (numéros et e-mails masqués), la voiture, les codes, les voyants, le bruit et les causes proposées
par DALIL. Une demande restée sans réponse 24 h s'ouvre aux mécaniciens de toutes les wilayas. Le premier qui répond :
- confirme la première cause ;
- ou nomme une autre cause proposée, ou une autre pièce du référentiel ;
- ou dit qu'il faut voir la voiture (« unsure »).
Le client voit la réponse dans son diagnostic (et le garage du mécanicien, s'il est vérifié). Chaque réponse devient
un vrai exemple candidat pour l'entraînement (`python -m app.export_retours`), à relire comme les autres.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy import or_, select, update
from sqlalchemy.orm import Session

from ..models import Commune, DiagnosisSession, Fault, PartCategory, SecondOpinion, Shop, ShopMember, User, VehicleVariant
from .recommendation import RECOMMENDABLE_STATUSES

MAX_OPEN = 3             # demandes sans réponse en même temps, par client
OPEN_TO_ALL = timedelta(hours=24)   # sans réponse après ce délai : visible des mécaniciens de toutes les wilayas
VERDICTS = ("confirm", "other", "unsure")


def _aware(d: datetime | None) -> datetime | None:
    return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)) if d else None


def _iso(d: datetime | None) -> str | None:
    d = _aware(d)
    return d.isoformat() if d else None


def wilaya_of(db: Session, user: User) -> str | None:
    c = db.get(Commune, user.commune_id) if user.commune_id else None
    return c.wilaya_code if c else None


def causes(sess: DiagnosisSession) -> list[dict]:
    return [c for c in ((sess.result_json or {}).get("causes") or []) if isinstance(c, dict)]


def request(db: Session, sess: DiagnosisSession, user: User, question: str | None) -> SecondOpinion:
    if not causes(sess):
        raise HTTPException(422, "Ce diagnostic ne propose aucune cause à faire vérifier")
    old = db.scalar(select(SecondOpinion).where(SecondOpinion.session_id == sess.id))
    if old is not None and old.status != "cancelled":
        return old
    open_count = len(list(db.scalars(select(SecondOpinion.id).where(SecondOpinion.user_id == user.id,
                                                                    SecondOpinion.status == "open"))))
    if open_count >= MAX_OPEN:
        raise HTTPException(429, "Vous attendez déjà trois avis : attendez une réponse avant d'en demander un autre")
    op = old or SecondOpinion(session_id=sess.id, user_id=user.id)
    op.wilaya_code, op.question, op.status = wilaya_of(db, user), question, "open"
    op.created_at = datetime.now(timezone.utc)
    op.mechanic_user_id = op.verdict = op.fault_id = op.category_id = op.note = op.answered_at = op.seen_at = None
    db.add(op)
    db.flush()
    return op


def mechanics_to_notify(db: Session, op: SecondOpinion) -> list[int]:
    """Mécaniciens de la wilaya dont le garage est vérifié (les seuls à pouvoir répondre, voir `verified_mechanic`)."""
    garage = (Shop.shop_type == "garage") & Shop.status.in_(RECOMMENDABLE_STATUSES)
    owners = select(Shop.owner_user_id).where(garage, Shop.owner_user_id.is_not(None))
    staff = select(ShopMember.user_id).join(Shop, Shop.id == ShopMember.shop_id).where(garage, ShopMember.status == "active")
    q = select(User.id).where(User.role == "mechanic", User.id != op.user_id, or_(User.id.in_(owners), User.id.in_(staff)))
    if op.wilaya_code:
        q = q.join(Commune, Commune.id == User.commune_id).where(Commune.wilaya_code == op.wilaya_code)
    return list(db.scalars(q.limit(200)))


def _garage(db: Session, mechanic_id: int | None) -> dict | None:
    from ..routers.mechanic import verified_garage
    g = verified_garage(db, mechanic_id) if mechanic_id else None
    return {"id": g.id, "name": g.name} if g else None


def client_out(db: Session, op: SecondOpinion) -> dict:
    """Ce que voit le client : l'état et la réponse (jamais le nom ni le numéro du mécanicien ; son garage s'il est
    vérifié, pour pouvoir y aller)."""
    fault = db.get(Fault, op.fault_id) if op.fault_id else None
    cat = db.get(PartCategory, op.category_id) if op.category_id else None
    return {"id": op.id, "status": op.status, "question": op.question, "created_at": _iso(op.created_at),
            "answered_at": _iso(op.answered_at), "verdict": op.verdict,
            "fault": fault.name_fr if fault else None,
            "part": {"category_id": cat.id, "name": cat.name_fr} if cat else None,
            "note": op.note, "garage": _garage(db, op.mechanic_user_id) if op.status == "answered" else None}


def visible_query(db: Session, mechanic: User):
    """Demandes ouvertes qu'un mécanicien peut voir : sa wilaya, sans wilaya, ou ouvertes à tous après 24 h."""
    mine = wilaya_of(db, mechanic)
    since = datetime.now(timezone.utc) - OPEN_TO_ALL
    where = [SecondOpinion.wilaya_code.is_(None), SecondOpinion.created_at < since]
    if mine:
        where.append(SecondOpinion.wilaya_code == mine)
    return (select(SecondOpinion).where(SecondOpinion.status == "open", SecondOpinion.user_id != mechanic.id, or_(*where))
            .order_by(SecondOpinion.created_at))


def mechanic_out(db: Session, op: SecondOpinion) -> dict:
    """Ce que voit le mécanicien : le cas, sans rien qui désigne le client."""
    from ..export_retours import scrub
    sess = db.get(DiagnosisSession, op.session_id)
    v = db.get(VehicleVariant, sess.variant_id) if sess and sess.variant_id else None
    vehicle = (sess.result_json or {}).get("vehicle") if sess else None
    if v:
        engine = "" if v.engine == "Autre motorisation" else f" {v.engine}"
        vehicle = f"{v.model.brand.name} {v.model.name}{engine}"
    shown = [{"fault": c.get("fault"), "name": c.get("name"), "confidence": c.get("confidence"),
              "part": {"category_id": (c.get("part") or {}).get("category_id"), "name": (c.get("part") or {}).get("name")}}
             for c in (causes(sess)[:3] if sess else [])]
    fault = db.get(Fault, op.fault_id) if op.fault_id else None
    cat = db.get(PartCategory, op.category_id) if op.category_id else None
    return {"id": op.id, "status": op.status, "created_at": _iso(op.created_at), "vehicle": vehicle,
            "text": scrub(sess.input_text if sess else ""), "question": scrub(op.question or "") or None,
            "dtc_codes": (sess.dtc_codes or []) if sess else [], "lights": (sess.warning_lights or []) if sess else [],
            "sound": [s.get("type") for s in ((sess.engine_sound or []) if sess else []) if isinstance(s, dict)],
            "causes": shown, "verdict": op.verdict, "fault": fault.name_fr if fault else None,
            "part": cat.name_fr if cat else None, "note": op.note, "answered_at": _iso(op.answered_at)}


def answer(db: Session, op: SecondOpinion, mechanic: User, verdict: str, fault_slug: str | None,
           category_id: int | None, note: str | None) -> SecondOpinion:
    if op.user_id == mechanic.id:
        raise HTTPException(403, "Vous ne pouvez pas répondre à votre propre demande")
    sess = db.get(DiagnosisSession, op.session_id)
    shown = causes(sess) if sess else []
    fault_id = cat_id = None
    if verdict == "confirm":
        if not shown:
            raise HTTPException(422, "Ce diagnostic ne propose aucune cause")
        fault_slug, category_id = shown[0].get("fault"), (shown[0].get("part") or {}).get("category_id")
    elif verdict == "other":
        if fault_slug:
            pick = next((c for c in shown[1:] if c.get("fault") == fault_slug), None)
            if pick is None:
                raise HTTPException(422, "Choisissez une des causes proposées, ou une pièce")
            category_id = category_id or (pick.get("part") or {}).get("category_id")
        if not fault_slug and not category_id:
            raise HTTPException(422, "Choisissez une des causes proposées, ou une pièce")
    else:
        fault_slug, category_id = None, None
        if not note:
            raise HTTPException(422, "Dites en une phrase ce qu'il faut vérifier sur la voiture")
    if fault_slug:
        f = db.scalar(select(Fault).where(Fault.slug == fault_slug))
        fault_id = f.id if f else None
    if category_id is not None:
        if not db.get(PartCategory, category_id):
            raise HTTPException(422, "Pièce inconnue")
        cat_id = category_id
    now = datetime.now(timezone.utc)
    # Le premier qui répond l'emporte : la mise à jour ne touche la ligne que si elle est encore ouverte
    done = db.execute(update(SecondOpinion).where(SecondOpinion.id == op.id, SecondOpinion.status == "open").values(
        status="answered", mechanic_user_id=mechanic.id, verdict=verdict, fault_id=fault_id, category_id=cat_id,
        note=note, answered_at=now))
    if done.rowcount != 1:
        db.rollback()
        raise HTTPException(409, "Un autre mécanicien a déjà répondu à cette demande")
    db.commit()
    db.refresh(op)
    return op
