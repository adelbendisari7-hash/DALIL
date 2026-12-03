"""Pièces mises de côté : le client demande (POST /holds), le magasin répond (/shops/{id}/holds)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import PartHold, Shop, User
from ..security import current_user, feedback_limiter
from ..services import part_holds, push
from ..services import shop_team as team

router = APIRouter()


class HoldIn(BaseModel):
    product_id: int
    hours: int = Field(4, ge=1, le=48)


class HoldAction(BaseModel):
    action: str = Field(..., pattern="^(confirm|refuse|collected|no_show)$")


@router.post("/holds", status_code=201, dependencies=[Depends(feedback_limiter)])
def hold_create(body: HoldIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Demander à un magasin de garder un produit de son catalogue jusqu'à une heure donnée."""
    h = part_holds.create(db, user, body.product_id, body.hours)
    db.commit()
    out = part_holds.out(db, h)
    push.notify(db, team.recipients(db, h.shop_id, "requests"), "hold.new", "/espace-magasin",
                client=user.first_name or "Un client", title=h.title, until=part_holds.local_time(h.until))
    return out


@router.get("/me/holds")
def holds_mine(user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Pièces que le client a demandé de mettre de côté, les plus récentes d'abord (30 au plus)."""
    rows = list(db.scalars(select(PartHold).where(PartHold.user_id == user.id).order_by(PartHold.id.desc()).limit(30)))
    res = [part_holds.out(db, h) for h in rows]
    db.commit()   # expirations calculées à la lecture
    return res


@router.delete("/me/holds/{hold_id}", status_code=204)
def hold_cancel(hold_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    h = db.get(PartHold, hold_id)
    if not h or h.user_id != user.id:
        raise HTTPException(404, "Demande inconnue")
    part_holds.cancel(h)
    db.commit()


@router.get("/shops/{shop_id}/holds")
def shop_holds(shop_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Demandes de mise de côté reçues : à traiter d'abord, puis les plus récentes (50 au plus)."""
    team.shop_for(db, shop_id, user, "requests")
    rows = list(db.scalars(select(PartHold).where(PartHold.shop_id == shop_id).order_by(PartHold.id.desc()).limit(50)))
    res = [part_holds.out(db, h, for_shop=True) for h in rows]
    order = {"pending": 0, "confirmed": 1}
    res.sort(key=lambda r: order.get(r["status"], 2))
    db.commit()
    return res


@router.post("/shops/{shop_id}/holds/{hold_id}")
def shop_hold_action(shop_id: int, hold_id: int, body: HoldAction, user: User = Depends(current_user),
                     db: Session = Depends(get_db)):
    """Confirmer ou refuser (pas en stock) ; puis « retirée » ou « pas venu »."""
    team.shop_for(db, shop_id, user, "requests")
    h = db.get(PartHold, hold_id)
    if not h or h.shop_id != shop_id:
        raise HTTPException(404, "Demande inconnue pour ce magasin")
    part_holds.move(h, body.action)
    labels = {"confirm": "confirmée", "refuse": "refusée", "collected": "retirée", "no_show": "client pas venu"}
    team.log(db, shop_id, user, "hold." + body.action, f"{h.title} : {labels[body.action]}")
    db.commit()
    if body.action in ("confirm", "refuse"):
        shop = db.get(Shop, shop_id)
        push.notify(db, [h.user_id], "hold.confirmed" if body.action == "confirm" else "hold.refused", "/demandes",
                    shop=shop.name if shop else "", title=h.title, until=part_holds.local_time(h.until), code=h.code)
    return part_holds.out(db, h, for_shop=True)
