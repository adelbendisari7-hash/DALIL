"""Bilan des dépenses d'une voiture : carnet, papiers et pleins ; postes, mois, années, coût au kilomètre."""
from datetime import date, timedelta

from sqlalchemy import select

from app.models import VehicleVariant

from .conftest import login

API = "/api/v1"


def _d(days: int) -> str:
    return (date.today() + timedelta(days=days)).isoformat()


def test_bilan_des_depenses(client, db):
    h = login(client, "0697200001")
    vid = db.scalar(select(VehicleVariant).order_by(VehicleVariant.id)).id
    cid = client.post(f"{API}/me/vehicles", headers=h, json={"plate": "42001-115-31", "variant_id": vid}).json()["id"]
    car = f"{API}/me/vehicles/{cid}"
    empty = client.get(f"{car}/expenses", headers=h).json()
    assert empty["last_12"] == {"total": 0, "by_kind": {}, "km": None, "per_km": None} and len(empty["months"]) == 12

    # Entretien (opérations du référentiel), réparation (opération libre), passage sans prix
    client.post(f"{car}/maintenance", headers=h, json={"items": ["vidange", "filtre-air"], "km": 80000, "done_on": _d(-200), "price": 9000})
    client.post(f"{car}/maintenance", headers=h, json={"items": ["plaquettes"], "other": "Amortisseurs avant", "km": 82000,
                                                      "done_on": _d(-100), "price": 21000})
    client.post(f"{car}/maintenance", headers=h, json={"items": ["batterie"], "done_on": _d(-50)})
    # Passage d'il y a deux ans : compte dans son année, pas dans les 12 derniers mois
    client.post(f"{car}/maintenance", headers=h, json={"items": ["vidange"], "km": 60000, "done_on": _d(-730), "price": 7000})
    client.post(f"{car}/papers", headers=h, json={"kind": "assurance", "done_on": _d(-30), "valid_until": _d(335), "price": 18000})
    client.post(f"{car}/papers", headers=h, json={"kind": "controle", "done_on": _d(-30), "valid_until": _d(700)})
    client.post(f"{car}/fuel", headers=h, json={"km": 84000, "liters": 40, "price": 1824, "done_on": _d(-20)})
    client.post(f"{car}/fuel", headers=h, json={"km": 84600, "liters": 40, "done_on": _d(-5)})

    r = client.get(f"{car}/expenses", headers=h).json()
    last = r["last_12"]
    assert last["by_kind"] == {"carburant": 1824, "entretien": 9000, "reparations": 21000, "assurance": 18000}
    assert last["total"] == 49824
    assert last["km"] == 84600 - 80000 and last["per_km"] == round(49824 / 4600, 1)
    assert r["unpriced"] == {"visits": 1, "papers": 1, "fuel": 1}
    assert r["total"] == 49824 + 7000
    assert sum(m["total"] for m in r["months"]) == 49824
    assert r["months"][-1]["month"] == f"{date.today().year}-{date.today().month:02d}"
    old_year = (date.today() - timedelta(days=730)).year
    assert any(y["year"] == old_year and y["by_kind"].get("entretien", 0) >= 7000 for y in r["years"])

    # Voiture d'un autre client : rien n'est dévoilé
    assert client.get(f"{car}/expenses", headers=login(client, "0697200002")).status_code == 404
