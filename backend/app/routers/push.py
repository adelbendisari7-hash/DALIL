"""Notifications sur le téléphone : abonnement depuis « Mon compte », désabonnement, essai."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import PushSubscription, User
from ..security import current_user, feedback_limiter
from ..services import push

router = APIRouter()
MAX_DEVICES = 10


class Keys(BaseModel):
    p256dh: str = Field(..., max_length=200)
    auth: str = Field(..., max_length=100)


class SubscriptionIn(BaseModel):
    endpoint: str = Field(..., max_length=600, pattern="^https://")
    keys: Keys

    @field_validator("endpoint")
    @classmethod
    def _known_service(cls, v: str) -> str:
        if not push.push_host_ok(v):
            raise ValueError("Service de notifications inconnu")
        return v


@router.get("/push/config")
def push_config():
    """Clé publique à donner au navigateur ; `enabled` faux tant que l'envoi n'est pas configuré."""
    return {"enabled": push.enabled(), "public_key": push.public_key()}


@router.post("/me/push", status_code=201)
def push_subscribe(body: SubscriptionIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Ce téléphone reçoit les notifications de ce compte (un téléphone repris par un autre compte change de main)."""
    if not push.enabled():
        raise HTTPException(503, "Les notifications ne sont pas encore disponibles")
    sub = db.scalar(select(PushSubscription).where(PushSubscription.endpoint == body.endpoint))
    if sub is None:
        mine = list(db.scalars(select(PushSubscription).where(PushSubscription.user_id == user.id)
                               .order_by(PushSubscription.id)))
        for old in mine[: max(0, len(mine) - MAX_DEVICES + 1)]:
            db.delete(old)   # au-delà de 10 appareils, le plus ancien est retiré
        sub = PushSubscription(endpoint=body.endpoint, user_id=user.id, p256dh=body.keys.p256dh, auth=body.keys.auth)
        db.add(sub)
    else:
        sub.user_id, sub.p256dh, sub.auth = user.id, body.keys.p256dh, body.keys.auth
    db.commit()
    return {"ok": True}


class EndpointIn(BaseModel):
    endpoint: str = Field(..., max_length=600)


@router.post("/me/push/remove", status_code=204)
def push_unsubscribe(body: EndpointIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    sub = db.scalar(select(PushSubscription).where(PushSubscription.endpoint == body.endpoint,
                                                   PushSubscription.user_id == user.id))
    if sub:
        db.delete(sub)
        db.commit()


@router.post("/me/push/test", dependencies=[Depends(feedback_limiter)])
def push_test(user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Notification d'essai sur les téléphones de ce compte."""
    n = push.notify(db, [user.id], "test", "/compte")
    if n == 0:
        raise HTTPException(404, "Aucun téléphone abonné aux notifications sur ce compte")
    return {"devices": n}
