"""Pleins et consommation réelle d'une voiture du client.

Méthode du « plein à plein » : la consommation se mesure entre deux pleins complets. Les litres mis entre les deux
(pleins partiels compris, et celui qui ferme l'intervalle) divisés par les kilomètres parcourus. Les pleins partiels
notés avant le premier plein complet ne comptent pas, faute de point de départ.

Hausse anormale : au moins 3 mesures précédentes, et la dernière dépasse de 20 % ou plus leur médiane (les 6 plus
récentes). DALIL propose alors un diagnostic ; la conduite (ville, climatisation, charge) peut aussi l'expliquer.
"""
from __future__ import annotations

from datetime import date
from statistics import median

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..clock import today_algiers
from ..models import FuelFill, UserVehicle
from .maintenance import add_months

LITER_PRICE = (5, 500)    # DA par litre : hors de cette plage large, c'est une faute de frappe
RISE_THRESHOLD = 1.20     # +20 % au-dessus de l'habitude
MIN_HISTORY = 3           # mesures précédentes nécessaires pour parler d'habitude
BASELINE_WINDOW = 6


def fills(db: Session, car: UserVehicle) -> list[FuelFill]:
    return list(db.scalars(select(FuelFill).where(FuelFill.user_vehicle_id == car.id)
                           .order_by(FuelFill.km, FuelFill.done_on, FuelFill.id)))


def segments(rows: list[FuelFill]) -> list[dict]:
    """Une mesure par plein complet qui suit un autre plein complet : {fill_id, km, liters, l_per_100, price}."""
    out, start, liters, price, priced = [], None, 0.0, 0.0, True
    for f in sorted(rows, key=lambda r: (r.km, r.done_on, r.id)):
        if start is None:
            if f.full:
                start, liters, price, priced = f, 0.0, 0.0, True
            continue
        liters += f.liters
        price += f.price or 0
        priced = priced and f.price is not None
        if f.full:
            dist = f.km - start.km
            if dist > 0:
                out.append({"fill_id": f.id, "done_on": f.done_on.isoformat(), "km": dist, "liters": round(liters, 2),
                            "l_per_100": round(liters / dist * 100, 1),
                            "cost_per_100": round(price / dist * 100) if priced else None})
            start, liters, price, priced = f, 0.0, 0.0, True
    return out


def rise(segs: list[dict]) -> dict | None:
    """Hausse anormale de la dernière mesure par rapport à l'habitude, ou None."""
    if len(segs) < MIN_HISTORY + 1:
        return None
    baseline = median(s["l_per_100"] for s in segs[-1 - BASELINE_WINDOW:-1])
    last = segs[-1]["l_per_100"]
    if baseline <= 0 or last < baseline * RISE_THRESHOLD:
        return None
    return {"last": last, "usual": round(baseline, 1), "pct": round((last / baseline - 1) * 100)}


def fill_out(f: FuelFill, seg: dict | None = None) -> dict:
    return {"id": f.id, "done_on": f.done_on.isoformat(), "km": f.km, "liters": f.liters, "price": f.price, "full": f.full,
            "station": f.station, "price_per_liter": round(f.price / f.liters, 2) if f.price and f.liters else None,
            "l_per_100": seg["l_per_100"] if seg else None}


def summary(db: Session, car: UserVehicle) -> dict:
    rows = fills(db, car)
    segs = segments(rows)
    by_fill = {s["fill_id"]: s for s in segs}
    dist = sum(s["km"] for s in segs)
    avg = round(sum(s["liters"] for s in segs) / dist * 100, 1) if dist else None
    year_ago = today_algiers().replace(year=today_algiers().year - 1) if not (today_algiers().month == 2 and today_algiers().day == 29) \
        else date(today_algiers().year - 1, 2, 28)
    recent = [f for f in rows if f.done_on > year_ago]
    return {"fills": [fill_out(f, by_fill.get(f.id)) for f in reversed(rows)],
            "last": segs[-1]["l_per_100"] if segs else None,
            "average": avg,
            "measures": len(segs),
            "rise": rise(segs),
            "spent_12_months": round(sum(f.price or 0 for f in recent)),
            "liters_12_months": round(sum(f.liters for f in recent), 1)}


def status(db: Session, car: UserVehicle) -> dict:
    """Résumé pour le témoin « Carburant » de la voiture (sans la liste des pleins)."""
    rows = fills(db, car)
    segs = segments(rows)
    return {"last": segs[-1]["l_per_100"] if segs else None, "rise": rise(segs), "count": len(rows)}


def check_order(db: Session, car: UserVehicle, done_on: date, km: int, exclude_id: int | None = None) -> str | None:
    """Le compteur ne recule pas : un plein ne peut pas avoir plus de kilomètres qu'un plein plus récent, ni moins
    qu'un plein plus ancien. Renvoie le message d'erreur, ou None."""
    for f in fills(db, car):
        if f.id == exclude_id:
            continue
        if f.done_on < done_on and f.km > km:
            return f"Le compteur affichait déjà {f.km} km le {f.done_on.strftime('%d/%m/%Y')} : vérifiez le kilométrage"
        if f.done_on > done_on and f.km < km:
            return f"Le compteur affichait {f.km} km le {f.done_on.strftime('%d/%m/%Y')}, plus tard : vérifiez le kilométrage"
        if f.km == km:
            return "Un plein est déjà noté à ce kilométrage"
    return None
