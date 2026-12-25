"""Bilan des dépenses d'une voiture du client, calculé sur ce qu'il a déjà noté : carnet d'entretien (prix payé de
chaque passage), papiers (prix du contrôle technique et de l'assurance) et pleins.

Postes : « entretien » (passage dont toutes les opérations sont des entretiens du référentiel), « reparations »
(passage avec au moins une opération libre : pneus, amortisseurs, embrayage...), « controle », « assurance »,
« carburant ». Les lignes sans prix ne sont pas comptées, et leur nombre est rendu pour le dire au client.

Coût au kilomètre (12 derniers mois) : total des 12 mois divisé par les kilomètres parcourus dans ce temps, lus sur
les compteurs notés (pleins et passages). Rendu seulement à partir de 500 km, pour ne pas afficher un chiffre absurde.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..clock import today_algiers
from ..models import FuelFill, MaintenanceVisit, UserVehicle, VehicleDocument
from .maintenance import add_months

KINDS = ("carburant", "entretien", "reparations", "assurance", "controle")
MIN_KM_FOR_RATE = 500


def _visit_kind(v: MaintenanceVisit) -> str:
    return "reparations" if any(r.item == "autre" for r in v.records) else "entretien"


def lines(db: Session, car: UserVehicle) -> tuple[list[tuple[date, str, float]], dict[str, int], list[tuple[date, int]]]:
    """(date, poste, montant) de chaque dépense chiffrée ; nombre de lignes sans prix par source ; relevés du compteur."""
    out: list[tuple[date, str, float]] = []
    unpriced = {"visits": 0, "papers": 0, "fuel": 0}
    readings: list[tuple[date, int]] = []
    for v in db.scalars(select(MaintenanceVisit).where(MaintenanceVisit.user_vehicle_id == car.id)):
        if v.price is None:
            unpriced["visits"] += 1
        else:
            out.append((v.done_on, _visit_kind(v), v.price))
        if v.km is not None:
            readings.append((v.done_on, v.km))
    for d in db.scalars(select(VehicleDocument).where(VehicleDocument.user_vehicle_id == car.id)):
        when = d.done_on or d.created_at.date()
        if d.price is None:
            unpriced["papers"] += 1
        else:
            out.append((when, d.kind, d.price))
    for f in db.scalars(select(FuelFill).where(FuelFill.user_vehicle_id == car.id)):
        if f.price is None:
            unpriced["fuel"] += 1
        else:
            out.append((f.done_on, "carburant", f.price))
        readings.append((f.done_on, f.km))
    return out, unpriced, readings


def _by_kind(rows) -> dict[str, int]:
    acc: dict[str, float] = defaultdict(float)
    for _, kind, amount in rows:
        acc[kind] += amount
    return {k: round(acc[k]) for k in KINDS if acc.get(k)}


def summary(db: Session, car: UserVehicle, today: date | None = None) -> dict:
    today = today or today_algiers()
    rows, unpriced, readings = lines(db, car)
    start = add_months(today, -12)
    recent = [r for r in rows if start < r[0] <= today]

    # 12 derniers mois, du plus ancien au mois en cours (mois vides compris : l'axe du temps reste régulier)
    months = []
    for i in range(11, -1, -1):
        m = add_months(today.replace(day=1), -i)
        key = f"{m.year}-{m.month:02d}"
        in_month = [r for r in rows if (r[0].year, r[0].month) == (m.year, m.month)]
        months.append({"month": key, "total": round(sum(r[2] for r in in_month)), "by_kind": _by_kind(in_month)})

    years = []
    for y in sorted({r[0].year for r in rows}, reverse=True):
        in_year = [r for r in rows if r[0].year == y]
        years.append({"year": y, "total": round(sum(r[2] for r in in_year)), "by_kind": _by_kind(in_year)})

    kms = [km for d, km in readings if start < d <= today]
    driven = max(kms) - min(kms) if len(kms) >= 2 else None
    total_12 = round(sum(r[2] for r in recent))
    per_km = round(total_12 / driven, 1) if driven and driven >= MIN_KM_FOR_RATE else None
    return {"last_12": {"total": total_12, "by_kind": _by_kind(recent), "km": driven, "per_km": per_km},
            "months": months, "years": years, "total": round(sum(r[2] for r in rows)), "unpriced": unpriced}
