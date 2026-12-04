"""Géographie de tout le territoire (05/12/2026) : 69 wilayas, communes, et où ouvrir la carte d'un utilisateur."""
from __future__ import annotations

import re
import unicodedata

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Commune, Wilaya


def wilaya_out(w: Wilaya) -> dict:
    return {"code": w.code, "nom_fr": w.nom_fr, "nom_ar": w.nom_ar, "lat": w.lat, "lng": w.lng, "bbox": w.bbox}


def place(db: Session, commune_id: int | None) -> dict | None:
    """Commune et wilaya d'un compte ou d'un magasin, avec de quoi centrer la carte (commune, puis cadre de la wilaya)."""
    c = db.get(Commune, commune_id) if commune_id else None
    if c is None:
        return None
    w = db.get(Wilaya, c.wilaya_code)
    return {"commune_id": c.id, "commune": c.nom_fr, "commune_ar": c.nom_ar, "lat": c.lat, "lng": c.lng,
            "wilaya_code": c.wilaya_code, "wilaya": w.nom_fr if w else None, "wilaya_ar": w.nom_ar if w else None,
            "bbox": w.bbox if w else None}


def name_key(name: str) -> str:
    """« Bir El Djir », « bir el-djir », « BIR-EL-DJIR » -> même clé (accents, tirets et espaces ignorés)."""
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", s)


class CommuneFinder:
    """Retrouve une commune tapée dans un fichier (code ONS ou nom, wilaya facultative). Un même nom existe dans
    plusieurs wilayas (« Sidi Ali », « El Kerma ») : sans la wilaya, le nom ambigu est refusé plutôt que deviné."""

    def __init__(self, db: Session):
        self.by_code: dict[str, int] = {}
        self.by_name: dict[str, list[tuple[str, int]]] = {}
        wilaya_names = {w.code: name_key(w.nom_fr) for w in db.scalars(select(Wilaya))}
        self.wilaya_key = {v: k for k, v in wilaya_names.items()}
        for c in db.scalars(select(Commune)):
            self.by_code[c.code] = c.id
            self.by_name.setdefault(name_key(c.nom_fr), []).append((c.wilaya_code, c.id))

    def wilaya_code(self, raw: str | None) -> str | None:
        if not raw:
            return None
        raw = str(raw).strip()
        if raw.isdigit():
            return raw.zfill(2)
        return self.wilaya_key.get(name_key(raw))

    def find(self, raw: str, wilaya: str | None = None) -> int:
        raw = str(raw).strip()
        if raw in self.by_code:
            return self.by_code[raw]
        found = self.by_name.get(name_key(raw), [])
        w = self.wilaya_code(wilaya)
        if wilaya and w is None:
            raise ValueError(f"wilaya inconnue : {wilaya}")
        if w:
            found = [f for f in found if f[0] == w]
        if not found:
            raise ValueError(f"commune inconnue : {raw}")
        if len(found) > 1:
            raise ValueError(f"commune « {raw} » présente dans plusieurs wilayas : remplir la colonne wilaya")
        return found[0][1]


class WilayaFilter:
    """Magasins d'une wilaya, quand la position GPS manque : par la commune de la fiche, ou, sans commune, par la
    position du magasin dans le cadre de la wilaya. On montre les magasins de la wilaya, pas ceux de tout le pays."""

    def __init__(self, db: Session, wilaya: str):
        self.ids = set(db.scalars(select(Commune.id).where(Commune.wilaya_code == wilaya)))
        w = db.get(Wilaya, wilaya)
        self.bbox = w.bbox if w else None

    def __contains__(self, shop) -> bool:
        if shop.commune_id is not None:
            return shop.commune_id in self.ids
        if self.bbox and shop.lat is not None and shop.lng is not None:
            s, w, n, e = self.bbox
            return s <= shop.lat <= n and w <= shop.lng <= e
        return False


def communes_of(db: Session, wilaya: str | None) -> WilayaFilter | None:
    """Filtre d'une wilaya (None : pas de filtre)."""
    return WilayaFilter(db, wilaya) if wilaya else None
