"""Voiture d'occasion avant d'acheter, rappels de saison, carnet de la voiture à imprimer (05/12/2026)."""
from datetime import date

import pytest
from sqlalchemy import select

from app.models import Brand, Model, PushSubscription, VehicleVariant
from app.notifications import run as daily
from app.services import seasons
from app.services.push import ConsolePush

from .conftest import login

API = "/api/v1"


@pytest.fixture(autouse=True)
def _vide():
    ConsolePush.sent.clear()


def _variant(db, brand="Renault", model="Clio 4"):
    m = db.scalar(select(Model).join(Brand).where(Brand.name == brand, Model.name == model))
    return db.scalar(select(VehicleVariant).where(VehicleVariant.model_id == m.id))


# --- Voiture d'occasion ------------------------------------------------------

def test_occasion_points_entretiens_et_rappels(client, db):
    v = _variant(db)
    r = client.get(f"{API}/used-car/check", params={"variant_id": v.id, "year": 2016, "mileage_km": 165000})
    assert r.status_code == 200, r.text
    out = r.json()
    assert out["vehicle"].startswith("Renault Clio 4")
    ids = [it["id"] for s in out["sections"] for it in s["items"]]
    assert {"carte-grise", "chassis", "fumee", "voyants", "bruit"} <= set(ids) and len(ids) == len(set(ids))
    assert all(it["level"] in ("grave", "negocier") for s in out["sections"] for it in s["items"])
    # À 165 000 km : la distribution (tous les 80 000 km) a dû être faite deux fois, et elle passe en premier
    first = out["maintenance"][0]
    assert first["item"] == "distribution" and first["important"] and first["times"] == 2
    assert all(m["item"] != "filtre-carburant" for m in out["maintenance"]) or v.fuel == "diesel"
    assert isinstance(out["recalls"], list)
    # Rien n'est enregistré : aucune voiture de client créée
    from app.models import UserVehicle
    assert db.scalar(select(UserVehicle).where(UserVehicle.label.is_(None), UserVehicle.plate.is_(None))) is None


def test_occasion_sans_modele_ni_kilometrage(client):
    r = client.get(f"{API}/used-car/check", params={"label": "Chery Tiggo"})
    assert r.status_code == 200 and r.json()["maintenance"] == [] and r.json()["vehicle"] == "Chery Tiggo"
    assert client.get(f"{API}/used-car/check", params={"variant_id": 99999999}).status_code == 422
    assert client.get(f"{API}/used-car/check", params={"mileage_km": -5}).status_code == 422


def test_occasion_en_arabe(client):
    r = client.get(f"{API}/used-car/check", headers={"X-Lang": "ar"})
    assert r.json()["sections"][0]["name"] == "الوثائق"


# --- Rappels de saison --------------------------------------------------------

def test_saison_du_jour():
    assert seasons.current(date(2026, 3, 10))["id"] == "sable"
    assert seasons.current(date(2026, 6, 1))["id"] == "ete"
    assert seasons.current(date(2026, 10, 31))["id"] == "pluies"
    assert seasons.current(date(2026, 12, 31))["id"] == "hiver"
    assert seasons.current(date(2026, 8, 10)) is None


def test_rappel_de_saison_une_fois_par_an_et_seulement_avec_une_voiture(client, db):
    avec, sans = login(client, "0699300001"), login(client, "0699300002")
    client.patch(f"{API}/auth/me", headers=avec, json={"first_name": "Nadia", "lang": "ar"})
    for i, h in enumerate((avec, sans)):
        body = {"endpoint": f"https://fcm.googleapis.com/fcm/send/saison-{i}", "keys": {"p256dh": "cle", "auth": "secret"}}
        assert client.post(f"{API}/me/push", headers=h, json=body).status_code == 201
    assert client.post(f"{API}/me/vehicles", headers=avec, json={"plate": "77712-116-31", "label": "Dacia Logan"}).status_code == 201
    uid = client.get(f"{API}/auth/me", headers=avec).json()["id"]
    other = client.get(f"{API}/auth/me", headers=sans).json()["id"]

    def tips():   # rappels de saison reçus par les deux clients de ce test (d'autres tests ont aussi des abonnés)
        return [p for p in ConsolePush.sent if p["kind"] == "season.tip" and p["user_id"] in (uid, other)]

    daily(db, today=date(2026, 6, 1))
    sent = tips()
    assert len(sent) == 1 and sent[0]["user_id"] == uid                          # seulement celui qui a une voiture
    assert sent[0]["title"] == "قبل موجة الحر"                                   # dans la langue du client
    daily(db, today=date(2026, 6, 20))
    assert len(tips()) == 1                                                      # une seule fois par saison
    daily(db, today=date(2027, 6, 1))
    assert len(tips()) == 2                                                      # l'année suivante, de nouveau
    daily(db, today=date(2026, 8, 1))
    assert len(tips()) == 2
    # Dans le compte : la saison en cours, seulement pour qui a une voiture
    alerts = client.get(f"{API}/me/alerts", headers=sans).json()
    assert alerts["season"] is None
    db.query(PushSubscription).filter(PushSubscription.user_id.in_((uid, other))).delete()
    db.commit()


# --- Carnet à imprimer ----------------------------------------------------------

def test_carnet_avec_et_sans_prix(client, db):
    h = login(client, "0699300010")
    other = login(client, "0699300011")
    car = client.post(f"{API}/me/vehicles", headers=h, json={"plate": "55512-117-31", "variant_id": _variant(db).id,
                                                             "mileage_km": 90000}).json()
    cid = car["id"]
    assert client.post(f"{API}/me/vehicles/{cid}/maintenance", headers=h, json={
        "items": ["vidange"], "km": 90000, "done_on": "2026-11-02", "price": 6500, "note": "huile 5W30",
        "place": "Garage du quartier"}).status_code == 201
    assert client.post(f"{API}/me/vehicles/{cid}/papers", headers=h, json={
        "kind": "assurance", "valid_until": "2027-05-01", "price": 21000, "provider": "Assureur"}).status_code == 201
    assert client.post(f"{API}/me/vehicles/{cid}/papers", headers=h, json={
        "kind": "controle", "valid_until": "2027-09-01", "price": 2500}).status_code == 201
    full = client.get(f"{API}/me/vehicles/{cid}/booklet", headers=h).json()
    assert full["vehicle"]["plate"] == "55512-117-31" and full["visits"][0]["price"] == 6500
    assert {p["kind"] for p in full["papers"]} == {"controle", "assurance"} and full["expenses"]["total"] >= 6500
    assert any(u["item"] == "vidange" for u in full["upcoming"])
    assert "phone" not in str(full) and "0699300010" not in str(full)
    buyer = client.get(f"{API}/me/vehicles/{cid}/booklet?prices=false", headers=h).json()
    assert buyer["visits"][0]["price"] is None and buyer["visits"][0]["note"] is None
    assert [p["kind"] for p in buyer["papers"]] == ["controle"] and buyer["papers"][0]["price"] is None
    assert "expenses" not in buyer and "spent_12_months" not in buyer["fuel"]
    # La voiture d'un autre : même réponse qu'une voiture inconnue
    assert client.get(f"{API}/me/vehicles/{cid}/booklet", headers=other).status_code == 404
