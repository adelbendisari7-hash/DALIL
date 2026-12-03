"""Pièce mise de côté : le client demande, le magasin confirme ou refuse, puis note « retirée » ou « pas venu ».

Règles :
- produit en stock d'un magasin recommandable qui a un gérant sur DALIL (sinon personne ne répondrait) ;
- de 1 à 48 heures ; 3 demandes en cours au plus par client, une seule par produit ;
- une demande en attente ou confirmée dont l'heure est passée devient « expirée » (calculé à la lecture) ;
- le magasin voit le prénom du client et un code de retrait à 4 chiffres, jamais son numéro de téléphone.
"""
from __future__ import annotations

import secrets
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import PartHold, Product, Shop, User
from .recommendation import RECOMMENDABLE_STATUSES

ACTIVE = ("pending", "confirmed")
MAX_ACTIVE = 3
MAX_HOURS = 48
# Passages permis : magasin (confirm, refuse, collected, no_show) et client (cancel)
SHOP_MOVES = {"confirm": ("pending", "confirmed"), "refuse": ("pending", "refused"),
              "collected": ("confirmed", "collected"), "no_show": ("confirmed", "no_show")}


def _aware(d: datetime) -> datetime:
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def local_time(d: datetime) -> str:
    """Heure d'Alger, pour les notifications : « 18h30 » aujourd'hui, sinon « 04/12 18h30 »."""
    from .shop_onboarding import ALGIERS
    t = _aware(d).astimezone(ALGIERS)
    hm = f"{t.hour}h{t.minute:02d}"
    return hm if t.date() == datetime.now(ALGIERS).date() else f"{t:%d/%m} {hm}"


def refresh(h: PartHold, now: datetime | None = None) -> PartHold:
    if h.status in ACTIVE and _aware(h.until) < (now or datetime.now(timezone.utc)):
        h.status = "expired"
    return h


def create(db: Session, user: User, product_id: int, hours: int) -> PartHold:
    p = db.get(Product, product_id)
    shop = db.get(Shop, p.shop_id) if p else None
    if p is None or shop is None or shop.status not in RECOMMENDABLE_STATUSES:
        raise HTTPException(404, "Produit inconnu")
    if not p.in_stock:
        raise HTTPException(409, "Ce produit n'est plus en stock dans ce magasin")
    if shop.owner_user_id is None:
        raise HTTPException(409, "Ce magasin ne répond pas encore sur DALIL : appelez-le pour qu'il vous garde la pièce")
    if not 1 <= hours <= MAX_HOURS:
        raise HTTPException(422, "Durée de 1 à 48 heures")
    mine = [refresh(h) for h in db.scalars(select(PartHold).where(PartHold.user_id == user.id, PartHold.status.in_(ACTIVE)))]
    active = [h for h in mine if h.status in ACTIVE]
    if any(h.product_id == p.id for h in active):
        raise HTTPException(409, "Vous avez déjà demandé de mettre cette pièce de côté")
    if len(active) >= MAX_ACTIVE:
        raise HTTPException(409, "3 pièces mises de côté au plus en même temps : annulez-en une")
    h = PartHold(shop_id=shop.id, product_id=p.id, user_id=user.id, title=p.title, price=p.price,
                 code=f"{secrets.randbelow(10_000):04d}", until=datetime.now(timezone.utc) + timedelta(hours=hours))
    db.add(h)
    return h


def move(h: PartHold, action: str) -> None:
    refresh(h)
    src, dst = SHOP_MOVES[action]
    if h.status != src:
        raise HTTPException(409, "Cette demande a déjà changé : rechargez la page")
    h.status = dst
    if action in ("confirm", "refuse"):
        h.answered_at = datetime.now(timezone.utc)


def cancel(h: PartHold) -> None:
    refresh(h)
    if h.status not in ACTIVE:
        raise HTTPException(409, "Cette demande n'est plus en cours")
    h.status = "cancelled"


def out(db: Session, h: PartHold, for_shop: bool = False) -> dict:
    from ..schemas import shop_out
    refresh(h)
    d = {"id": h.id, "title": h.title, "price": h.price, "code": h.code, "status": h.status,
         "until": _aware(h.until).isoformat(), "created_at": _aware(h.created_at).isoformat(), "product_id": h.product_id}
    if for_shop:
        u = db.get(User, h.user_id)
        d.update(shop_id=h.shop_id, client=(u.first_name or (u.name or "").split(" ")[0] or "Client") if u else "Client")
    else:
        d["shop"] = shop_out(db.get(Shop, h.shop_id), full=False)
    return d
