"""Pleins et consommation réelle : plein à plein, pleins partiels, hausse anormale, compteur qui ne recule pas."""
from datetime import date, timedelta
from types import SimpleNamespace

from sqlalchemy import select

from app.models import VehicleVariant
from app.services.fuel import rise, segments

from .conftest import login

API = "/api/v1"


def _car(client, db, phone, plate):
    h = login(client, phone)
    vid = db.scalar(select(VehicleVariant).order_by(VehicleVariant.id)).id
    cid = client.post(f"{API}/me/vehicles", headers=h, json={"plate": plate, "variant_id": vid, "mileage_km": 50000}).json()["id"]
    return h, cid


def _d(days: int) -> str:
    return (date.today() + timedelta(days=days)).isoformat()


def _f(i, km, liters, full=True, price=None):
    return SimpleNamespace(id=i, km=km, liters=liters, full=full, price=price, done_on=date(2026, 1, 1) + timedelta(days=i))


def test_plein_a_plein_avec_plein_partiel():
    # Premier plein complet : point de départ. Puis 20 L partiels et 30 L complets sur 700 km -> 50 L / 700 km
    segs = segments([_f(1, 1000, 40), _f(2, 1300, 20, full=False, price=1000), _f(3, 1700, 30, price=1500)])
    assert len(segs) == 1 and segs[0]["km"] == 700 and segs[0]["l_per_100"] == 7.1
    assert segs[0]["cost_per_100"] == round(2500 / 700 * 100)
    # Plein partiel avant le premier plein complet : ignoré ; un prix manquant -> pas de coût aux 100 km
    segs = segments([_f(1, 900, 10, full=False), _f(2, 1000, 40), _f(3, 1500, 35)])
    assert [s["l_per_100"] for s in segs] == [7.0] and segs[0]["cost_per_100"] is None


def test_hausse_anormale():
    habituel = [{"l_per_100": x} for x in (6.8, 7.0, 7.2)]
    assert rise(habituel + [{"l_per_100": 7.5}]) is None
    r = rise(habituel + [{"l_per_100": 8.6}])
    assert r == {"last": 8.6, "usual": 7.0, "pct": 23}
    assert rise(habituel[:2] + [{"l_per_100": 12.0}]) is None      # pas assez d'historique


def test_pleins_par_l_api(client, db):
    h, cid = _car(client, db, "0697100001", "41001-115-31")
    url = f"{API}/me/vehicles/{cid}/fuel"
    for i, (km, l) in enumerate([(50000, 40), (50500, 35), (51000, 35), (51500, 35), (52000, 43)]):
        r = client.post(url, headers=h, json={"done_on": _d(-50 + i * 10), "km": km, "liters": l, "price": l * 45.6})
        assert r.status_code == 201, r.text
    s = client.get(url, headers=h).json()
    assert s["measures"] == 4 and s["last"] == 8.6 and s["average"] == 7.4
    assert s["rise"] and s["rise"]["pct"] == 23
    assert s["fills"][0]["km"] == 52000 and s["fills"][0]["l_per_100"] == 8.6 and s["fills"][0]["price_per_liter"] == 45.6
    assert s["spent_12_months"] == round(188 * 45.6)
    car = next(c for c in client.get(f"{API}/me/vehicles", headers=h).json() if c["id"] == cid)
    assert car["mileage_km"] == 52000 and car["fuel"]["last"] == 8.6 and car["fuel"]["rise"] and car["fuel"]["count"] == 5

    # Le compteur ne recule pas ; un même kilométrage ne se note pas deux fois
    assert client.post(url, headers=h, json={"done_on": _d(0), "km": 51800, "liters": 20}).status_code == 422
    assert client.post(url, headers=h, json={"done_on": _d(-45), "km": 51700, "liters": 20}).status_code == 422
    assert client.post(url, headers=h, json={"km": 52000, "liters": 20}).status_code == 422
    assert client.post(url, headers=h, json={"done_on": _d(3), "km": 53000, "liters": 20}).status_code == 422

    # Correction du dernier plein (fautes de frappe) puis suppression
    last = s["fills"][0]["id"]
    r = client.put(f"{url}/{last}", headers=h, json={"done_on": _d(-10), "km": 52000, "liters": 35})
    assert r.status_code == 200 and r.json()["rise"] is None
    assert client.delete(f"{url}/{last}", headers=h).status_code == 204
    assert client.get(url, headers=h).json()["measures"] == 3


def test_pleins_prives(client, db):
    h, cid = _car(client, db, "0697100002", "41002-115-31")
    client.post(f"{API}/me/vehicles/{cid}/fuel", headers=h, json={"km": 50100, "liters": 30})
    autre = login(client, "0697100003")
    assert client.get(f"{API}/me/vehicles/{cid}/fuel", headers=autre).status_code == 404
    assert client.post(f"{API}/me/vehicles/{cid}/fuel", headers=autre, json={"km": 60000, "liters": 30}).status_code == 404


def test_pleins_non_transmis_a_la_revente(client, db):
    h, cid = _car(client, db, "0697100004", "41004-115-31")
    client.post(f"{API}/me/vehicles/{cid}/fuel", headers=h, json={"km": 50100, "liters": 30, "station": "Station du vendeur"})
    code = client.post(f"{API}/me/vehicles/{cid}/transfer", headers=h, json={}).json()["code"]
    acheteur = login(client, "0697100005")
    r = client.post(f"{API}/me/vehicle-transfers/accept", headers=acheteur, json={"code": code, "plate": "41004-115-31"})
    assert r.status_code == 200, r.text
    assert client.get(f"{API}/me/vehicles/{cid}/fuel", headers=acheteur).json()["fills"] == []


def test_phrase_de_hausse_comprise_par_le_diagnostic(client):
    """Texte envoyé par le bouton « Lancer un diagnostic » (fuel.diagText dans frontend/messages/fr.json)."""
    text = "Ma voiture consomme plus de carburant que d'habitude : 8,6 L/100 km au lieu de 7 L/100 km"
    r = client.post(f"{API}/diagnosis", json={"text": text}).json()
    assert r["status"] != "unknown", r["status"]
    assert r["causes"], r
