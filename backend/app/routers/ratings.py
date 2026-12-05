"""Notes en étoiles et avis sur les magasins, casses et garages (05/12/2026) ; règles dans services/ratings.py."""
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Shop, ShopRating, User
from ..security import client_hash, current_user, current_user_optional, feedback_limiter, log_admin, require_admin
from ..services import push
from ..services import ratings as svc
from ..services import shop_team as team
from ..services.recommendation import RECOMMENDABLE_STATUSES

router = APIRouter()
LIST_LIMIT = 50


class RatingIn(BaseModel):
    stars: int = Field(..., ge=1, le=5)
    welcome: int | None = Field(None, ge=1, le=5)   # accueil du vendeur, facultatif
    comment: str | None = Field(None, max_length=svc.MAX_TEXT)


class ReplyIn(BaseModel):
    text: str = Field(..., min_length=1, max_length=svc.MAX_TEXT)


class ReasonIn(BaseModel):
    reason: str = Field(..., min_length=3, max_length=300)


def _visible_shop(db: Session, shop_id: int) -> Shop:
    shop = db.get(Shop, shop_id)
    if not shop or shop.status not in RECOMMENDABLE_STATUSES:
        raise HTTPException(404, "Magasin inconnu")
    return shop


def _rating(db: Session, shop_id: int, rating_id: int) -> ShopRating:
    r = db.get(ShopRating, rating_id)
    if not r or r.shop_id != shop_id:
        raise HTTPException(404, "Avis inconnu")
    return r


@router.get("/shops/{shop_id}/ratings")
def ratings_list(shop_id: int, offset: int = Query(0, ge=0), db: Session = Depends(get_db),
                 user: User | None = Depends(current_user_optional)):
    """Avis visibles d'un magasin, du plus récent au plus ancien, avec la moyenne et la répartition des étoiles.
    `mine` : l'avis du client connecté (même masqué, pour qu'il le retrouve) ; `can_rate` : faux pour l'équipe."""
    shop = _visible_shop(db, shop_id)
    rows = list(db.scalars(select(ShopRating).where(ShopRating.shop_id == shop.id, ShopRating.hidden_at.is_(None))
                           .order_by(ShopRating.updated_at.desc(), ShopRating.id.desc()).offset(offset).limit(LIST_LIMIT)))
    mine = db.scalar(select(ShopRating).where(ShopRating.shop_id == shop.id, ShopRating.user_id == user.id)) if user else None
    staff = bool(user and team.membership(db, shop, user)[0])
    return {"summary": svc.summary(db, shop.id),
            "ratings": [svc.rating_out(db, r, mine=bool(user and r.user_id == user.id)) for r in rows],
            "mine": svc.rating_out(db, mine, mine=True) if mine else None,
            "can_rate": bool(user) and not staff, "staff": staff}


@router.put("/shops/{shop_id}/rating", dependencies=[Depends(feedback_limiter)])
def rating_put(shop_id: int, body: RatingIn, request: Request, db: Session = Depends(get_db),
               user: User = Depends(current_user)):
    """Donner ou modifier son avis. « Avis vérifié » si le client a vraiment eu affaire au magasin."""
    shop = _visible_shop(db, shop_id)
    if team.membership(db, shop, user)[0]:
        raise HTTPException(403, "Vous ne pouvez pas noter votre propre magasin")
    if svc.given_today(db, user.id) >= svc.MAX_PER_DAY:
        raise HTTPException(429, "Trop d'avis aujourd'hui : réessayez demain")
    r = db.scalar(select(ShopRating).where(ShopRating.shop_id == shop.id, ShopRating.user_id == user.id))
    created = r is None
    if created:
        r = ShopRating(shop_id=shop.id, user_id=user.id)
        db.add(r)
    r.stars, r.welcome, r.comment = body.stars, body.welcome, svc.clean_text(body.comment)
    r.verified = bool(r.verified) or svc.had_contact(db, shop.id, user, client_hash(request))
    r.updated_at = datetime.now(timezone.utc)
    if not created:              # avis modifié : il repasse devant l'administrateur s'il avait été masqué
        r.reported_at = r.report_reason = None
    db.flush()
    if created:
        push.notify(db, team.recipients(db, shop.id, "profile"), "rating.new", "/espace-magasin",
                    shop=shop.name, stars=body.stars)
    db.commit()
    return svc.rating_out(db, r, mine=True)


@router.delete("/shops/{shop_id}/rating", status_code=204)
def rating_delete(shop_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    r = db.scalar(select(ShopRating).where(ShopRating.shop_id == shop_id, ShopRating.user_id == user.id))
    if not r:
        raise HTTPException(404, "Avis inconnu")
    db.delete(r)
    db.commit()


# --- Équipe du magasin -----------------------------------------------------------------------------------------

@router.get("/shops/{shop_id}/ratings/staff")
def ratings_staff(shop_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    """Tous les avis du magasin pour son équipe (accès « fiche »), masqués et signalés compris."""
    shop = team.shop_for(db, shop_id, user, "profile")
    rows = db.scalars(select(ShopRating).where(ShopRating.shop_id == shop.id)
                      .order_by(ShopRating.updated_at.desc(), ShopRating.id.desc()).limit(200))
    return {"summary": svc.summary(db, shop.id), "ratings": [svc.rating_out(db, r, staff=True) for r in rows]}


@router.post("/shops/{shop_id}/ratings/{rating_id}/reply")
def rating_reply(shop_id: int, rating_id: int, body: ReplyIn, db: Session = Depends(get_db),
                 user: User = Depends(current_user)):
    """Réponse du magasin sous l'avis (une seule, qu'il peut corriger)."""
    shop = team.shop_for(db, shop_id, user, "profile")
    r = _rating(db, shop.id, rating_id)
    text = svc.clean_text(body.text)
    if not text:
        raise HTTPException(422, "Réponse vide")
    r.reply, r.reply_at = text, datetime.now(timezone.utc)
    team.log(db, shop.id, user, "rating.reply", f"avis {r.id}")
    db.commit()
    return svc.rating_out(db, r, staff=True)


@router.post("/shops/{shop_id}/ratings/{rating_id}/report")
def rating_report(shop_id: int, rating_id: int, body: ReasonIn, db: Session = Depends(get_db),
                  user: User = Depends(current_user)):
    """Le magasin signale un avis injurieux ou mensonger : l'administrateur décide de le masquer ou non."""
    shop = team.shop_for(db, shop_id, user, "profile")
    r = _rating(db, shop.id, rating_id)
    r.reported_at, r.report_reason = datetime.now(timezone.utc), body.reason.strip()
    team.log(db, shop.id, user, "rating.report", f"avis {r.id}")
    db.commit()
    return svc.rating_out(db, r, staff=True)


# --- Administration --------------------------------------------------------------------------------------------

@router.get("/admin/ratings", dependencies=[Depends(require_admin)])
def admin_ratings(status: str = Query("reported", pattern="^(reported|hidden|all)$"), db: Session = Depends(get_db)):
    query = select(ShopRating).order_by(ShopRating.updated_at.desc()).limit(200)
    if status == "reported":
        query = query.where(ShopRating.reported_at.is_not(None), ShopRating.hidden_at.is_(None))
    elif status == "hidden":
        query = query.where(ShopRating.hidden_at.is_not(None))
    out = []
    for r in db.scalars(query):
        shop = db.get(Shop, r.shop_id)
        out.append({**svc.rating_out(db, r, staff=True), "shop_id": r.shop_id, "shop": shop.name if shop else None})
    return out


@router.post("/admin/ratings/{rating_id}/hide")
def admin_rating_hide(rating_id: int, body: ReasonIn, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    r = db.get(ShopRating, rating_id)
    if not r:
        raise HTTPException(404, "Avis inconnu")
    r.hidden_at, r.hidden_reason = datetime.now(timezone.utc), body.reason.strip()
    log_admin(db, admin, "rating.hide", str(r.id), {"reason": r.hidden_reason})
    db.commit()
    return svc.rating_out(db, r, staff=True)


@router.post("/admin/ratings/{rating_id}/show")
def admin_rating_show(rating_id: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    """Avis remis en ligne (signalement rejeté)."""
    r = db.get(ShopRating, rating_id)
    if not r:
        raise HTTPException(404, "Avis inconnu")
    r.hidden_at = r.hidden_reason = None
    r.reported_at = r.report_reason = None
    log_admin(db, admin, "rating.show", str(r.id))
    db.commit()
    return svc.rating_out(db, r, staff=True)
