"""« Vérifier une voiture d'occasion avant d'acheter » (05/12/2026), sans compte.

Pour un modèle, une année et un kilométrage : les points à vérifier (`data/seed/occasion.json`, rédigés par l'équipe),
les entretiens qui ont dû être faits à ce kilométrage (référentiel indicatif de l'entretien : demander les factures),
et les rappels du constructeur publiés pour ce modèle (RappelConso). Ce que l'acheteur coche reste sur son téléphone :
rien n'est enregistré ici. Ce n'est pas une expertise.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..config import get_settings
from ..db import get_db
from ..models import UserVehicle, VehicleVariant
from ..services import maintenance, recalls

router = APIRouter(prefix="/used-car")


@lru_cache
def checklist() -> dict:
    path = Path(get_settings().data_dir) / "seed" / "occasion.json"
    return json.loads(path.read_text(encoding="utf-8"))


def maintenance_due(mileage_km: int | None, fuel: str | None) -> list[dict]:
    """Entretiens dont l'intervalle est dépassé à ce kilométrage : ils ont dû être faits au moins une fois."""
    if not mileage_km:
        return []
    important = set(checklist().get("important_maintenance", []))
    out = []
    for it in maintenance.items():
        if it.get("fuel") and fuel and it["fuel"] != fuel:
            continue
        if mileage_km >= it["km"]:
            out.append({"item": it["slug"], "name": it["name"], "why": it["why"], "every_km": it["km"],
                        "times": mileage_km // it["km"], "important": it["slug"] in important})
    return sorted(out, key=lambda x: (not x["important"], -x["every_km"]))


@router.get("/check")
def check(variant_id: int | None = None, label: str | None = Query(None, max_length=120),
          year: int | None = Query(None, ge=1950, le=2100), mileage_km: int | None = Query(None, ge=0, le=3_000_000),
          db: Session = Depends(get_db)):
    variant = db.get(VehicleVariant, variant_id) if variant_id else None
    if variant_id and not variant:
        raise HTTPException(422, "Véhicule inconnu")
    car = UserVehicle(variant=variant, label=" ".join((label or "").split()) or None, year=year)   # jamais enregistrée
    if variant:
        engine = "" if variant.engine == "Autre motorisation" else f" {variant.engine}"
        vehicle = f"{variant.model.brand.name} {variant.model.name}{engine}"
    else:
        vehicle = car.label
    found = recalls.for_car(db, car) if (variant or car.label) else []
    if car in db:   # par sécurité : la voiture de l'acheteur n'est jamais enregistrée
        db.expunge(car)
    return {"vehicle": vehicle, "year": year, "mileage_km": mileage_km,
            "sections": checklist()["sections"],
            "maintenance": maintenance_due(mileage_km, variant.fuel if variant else None),
            "recalls": found}
