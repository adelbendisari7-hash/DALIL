"""Recherche de pièces (synonymes compris) et résolution de texte libre vers le référentiel."""
from __future__ import annotations

import difflib
import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Brand, Model, PartCategory, VehicleVariant
from .diagnosis.normalize import normalize


YEAR_RE = re.compile(r"\b(19[89]\d|20[0-4]\d)\b")


class CatalogIndex:
    """Référentiel lu une seule fois (pièces, marques, modèles, motorisations), avec les noms déjà normalisés. Un import
    de 500 lignes le partage pour toutes ses lignes ; une recherche isolée en construit un."""

    def __init__(self, db: Session):
        self.db = db
        self._parts: list[tuple[PartCategory, list[str]]] | None = None
        self._cars: list[tuple[str, list[tuple[str, list[tuple[str, VehicleVariant]]]]]] | None = None
        self._categories: dict[str, PartCategory | None] = {}
        self._variants: dict[str, list[VehicleVariant]] = {}

    def parts(self) -> list[tuple[PartCategory, list[str]]]:
        if self._parts is None:
            self._parts = [(c, [normalize(c.name_fr), normalize(c.slug.replace("-", " ")), *map(normalize, c.synonyms or [])])
                           for c in self.db.scalars(select(PartCategory))]
        return self._parts

    def search(self, q: str, limit: int = 10) -> list[tuple[PartCategory, float]]:
        nq = normalize(q)
        if not nq:
            return []
        starts = re.compile(rf"\b{re.escape(nq)}")
        out = []
        for c, names in self.parts():
            best = 0.0
            for n in names:
                if nq == n:
                    best = max(best, 1.0)
                elif starts.search(n) or (n in nq and re.search(rf"\b{re.escape(n)}\b", nq)):
                    best = max(best, 0.85)
                elif best < 0.8:
                    best = max(best, difflib.SequenceMatcher(None, nq, n).ratio() * 0.8)
            if c.parent_id:  # préférer la sous-famille, plus précise, à la famille
                best += 0.02
            if best >= 0.55:
                out.append((c, round(min(best, 1.0), 3)))
        out.sort(key=lambda x: (-x[1], x[0].parent_id is None, x[0].id))
        return out[:limit]

    def category(self, label: str) -> PartCategory | None:
        key = (label or "").strip().lower()
        if not key:
            return None
        if key not in self._categories:
            exact = next((c for c, _ in self.parts() if c.slug == key), None)
            hits = [] if exact else self.search(label, limit=1)
            self._categories[key] = exact or (hits[0][0] if hits and hits[0][1] >= 0.8 else None)
        return self._categories[key]

    def cars(self):
        if self._cars is None:
            variants: dict[int, list] = {}
            for v in self.db.scalars(select(VehicleVariant).order_by(VehicleVariant.id)):
                variants.setdefault(v.model_id, []).append((normalize(v.engine), v))
            models: dict[int, list] = {}
            for m in sorted(self.db.scalars(select(Model)), key=lambda m: -len(m.name)):
                models.setdefault(m.brand_id, []).append((normalize(m.name), variants.get(m.id, [])))
            self._cars = [(normalize(b.name), models.get(b.id, []))
                          for b in sorted(self.db.scalars(select(Brand)), key=lambda b: -len(b.name))]
        return self._cars

    def variants(self, text: str) -> list[VehicleVariant]:
        """« Dacia Logan 1.5 dCi 2015 » -> variantes compatibles. Moteur et année facultatifs."""
        t = normalize(text)
        if t not in self._variants:
            self._variants[t] = self._find_variants(t)
        return self._variants[t]

    def _find_variants(self, t: str) -> list[VehicleVariant]:
        for brand, models in self.cars():
            if not t.startswith(brand):
                continue
            rest = t[len(brand):].strip()
            for model, variants in models:
                if not re.match(rf"{re.escape(model)}\b", rest):
                    continue
                tail = rest[len(model):].strip()
                year_m = YEAR_RE.search(tail)
                year = int(year_m.group(1)) if year_m else None
                wanted = YEAR_RE.sub("", tail).strip()
                return [v for engine, v in variants
                        if (not wanted or engine in wanted or wanted in engine)
                        and (not year or v.year_from <= year <= (v.year_to or 9999))]
        return []


def search_categories(db: Session, q: str, limit: int = 10) -> list[tuple[PartCategory, float]]:
    return CatalogIndex(db).search(q, limit)


def resolve_category(db: Session, label: str) -> PartCategory | None:
    return CatalogIndex(db).category(label)


def resolve_variants(db: Session, text: str) -> list[VehicleVariant]:
    return CatalogIndex(db).variants(text)
