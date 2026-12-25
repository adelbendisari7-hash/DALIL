"""Fusion de deux fiches du même magasin (doublon OSM, terrain ou inscription), faite par l'administrateur.

Rien de ce qui est rattaché à la fiche supprimée ne doit disparaître : catalogue, prix, notes, pièces mises de côté,
équipe, réponses aux demandes, statistiques, carnets d'entretien des clients. Toute table qui a une clé vers `shops`
est déplacée, y compris une table ajoutée plus tard ; seules celles qui refusent deux lignes pour le même couple
(notes, employés, réponses, marques, familles) sont d'abord dédoublonnées.
"""
from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from ..models import Base, RequestResponse, Shop, ShopBrand, ShopCategory, ShopMember, ShopRating

COLUMNS = ("phone", "whatsapp", "commune_id", "lat", "lng", "address", "landmark", "osm_id", "photo_url", "owner_user_id",
           "sale_mode", "specialties", "survey", "surveyor", "visited_at")
LINKS = {"shop_brands", "shop_categories"}   # recopiées ligne à ligne (clé primaire magasin + marque ou famille)


def linked_columns() -> list:
    """Colonnes de toutes les tables qui désignent un magasin."""
    return [c for table in Base.metadata.sorted_tables for c in table.columns
            if any(fk.column.table.name == "shops" for fk in c.foreign_keys)]


def _empty(v) -> bool:
    return v is None or v == "" or v == []


def _copy_card(db: Session, src: Shop, dst: Shop) -> None:
    if _empty(dst.hours) and _empty(dst.opening):   # le texte et les horaires structurés vont ensemble
        dst.hours, dst.opening = src.hours, src.opening
    for col in COLUMNS:
        value = getattr(src, col)
        if _empty(getattr(dst, col)) and not _empty(value):
            if col in ("phone", "osm_id"):   # uniques : libérés avant d'être repris
                setattr(src, col, None)
                db.flush()
            setattr(dst, col, value)
    dst.parts_origin = sorted(set(dst.parts_origin or []) | set(src.parts_origin or []))
    have_b = {b.brand_id for b in dst.brands}
    dst.brands += [ShopBrand(brand_id=b.brand_id, source=b.source, confirmed_at=b.confirmed_at)
                   for b in src.brands if b.brand_id not in have_b]
    have_c = {c.category_id for c in dst.categories}
    dst.categories += [ShopCategory(category_id=c.category_id, source=c.source, confidence=c.confidence,
                                    confirmed_at=c.confirmed_at) for c in src.categories if c.category_id not in have_c]


def _rows(db: Session, model, shop: Shop) -> list:
    return list(db.scalars(select(model).where(model.shop_id == shop.id)))


def _dedupe(db: Session, src: Shop, dst: Shop) -> None:
    # Employés : un compte une seule fois, et le gérant n'est pas son propre employé
    known = {m.user_id for m in _rows(db, ShopMember, dst)}
    for m in _rows(db, ShopMember, src):
        if m.user_id in known:
            db.delete(m)
    db.flush()
    for m in _rows(db, ShopMember, src) + _rows(db, ShopMember, dst):
        if m.user_id == dst.owner_user_id:
            db.delete(m)
    # Notes : un avis par compte ; le plus récent est gardé, vérifié si l'un des deux l'était
    rated = {r.user_id: r for r in _rows(db, ShopRating, dst)}
    for r in _rows(db, ShopRating, src):
        other = rated.get(r.user_id)
        if other is None:
            continue
        keep, drop = (r, other) if r.updated_at > other.updated_at else (other, r)
        keep.verified, keep.updated_at = keep.verified or drop.verified, keep.updated_at
        db.delete(drop)
    # Même demande reçue par les deux fiches : la réponse donnée l'emporte sur « pas encore répondu »
    asked = {a.request_id: a for a in _rows(db, RequestResponse, dst)}
    for a in _rows(db, RequestResponse, src):
        other = asked.get(a.request_id)
        if other is not None:
            db.delete(other if a.responded_at and not other.responded_at else a)
    db.flush()


def merge(db: Session, src: Shop, dst: Shop) -> Shop:
    """Verse `src` dans `dst`, puis supprime `src` (sans valider la transaction)."""
    if src.owner_user_id and dst.owner_user_id and src.owner_user_id != dst.owner_user_id:
        raise HTTPException(409, "Ces deux fiches ont chacune leur gérant : réglez d'abord la question avec eux")
    _copy_card(db, src, dst)
    db.flush()
    _dedupe(db, src, dst)
    for col in linked_columns():
        if col.table.name in LINKS:
            continue
        # Une fusion n'est pas une modification : les dates « modifié le » restent celles d'avant
        dates = {c.name: c for c in col.table.columns if c.onupdate is not None}
        db.execute(update(col.table).where(col == src.id).values({col.name: dst.id, **dates}))
    db.expire_all()
    db.delete(src)
    db.flush()
    return dst
