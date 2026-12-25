"""Corrections de l'audit du 24/12/2026, points 10 et suivants (docs/audit-20261224.md) : import du catalogue, fiches des
magasins, suppression du compte, clients d'une même adresse, voitures et entretien."""
import io
from datetime import date, datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from openpyxl import Workbook
from sqlalchemy import func, select

from app.main import app
from app.models import Brand, ContactEvent, PartCategory, Product, Shop, User, UserVehicle, VehicleVariant
from app.security import RateLimiter, client_key, same_address
from app.services import maintenance, shop_reviews
from app.services.imports import _condition, _price

from .conftest import login, oran_commune

API = "/api/v1"
NOW = datetime.now(timezone.utc)
SAFE = TestClient(app, raise_server_exceptions=False)   # une erreur 500 se voit comme telle


def _owner(client, phone):
    h = login(client, phone)
    client.patch(f"{API}/auth/me", headers=h, json={"role": "shop_owner"})
    return login(client, phone)


def _new_shop(client, h, **kw):
    return SAFE.post(f"{API}/shops", headers=h, json={"name": "Pièces du Port", "lat": 35.7, "lng": -0.64, **kw})


def _import(h, sid, content, name="catalogue.csv", dry=False):
    return SAFE.post(f"{API}/shops/{sid}/products/import{'?dry_run=true' if dry else ''}", headers=h,
                     files={"file": (name, content)})


# --- 11. Import du catalogue ------------------------------------------------------------------------------------

@pytest.mark.parametrize("ecrit, attendu", [
    ("1 500 DA", 1500), ("1 500 DA", 1500), ("1 500,00 DZD", 1500), ("2.500,00", 2500), ("2,500.00", 2500),
    ("1.500", 1500), ("12.500", 12500), ("1.250.000", 1250000), ("950,5", 950.5), ("950.50", 950.5), ("4500", 4500),
    (4500, 4500), (4500.5, 4500.5), ("3500 دج", 3500), ("3500 dinars", 3500), ("", None), (None, None), ("0", 0)])
def test_prix_ecrits_comme_au_magasin(ecrit, attendu):
    assert _price(ecrit) == attendu


@pytest.mark.parametrize("ecrit", ["inf", "nan", "-5", -5, "à voir", "1500/2000", "1.50.00", "12 à 15", "1e9", float("nan")])
def test_prix_illisible_ou_impossible_refuse(ecrit):
    with pytest.raises(ValueError, match="prix (illisible|impossible)"):
        _price(ecrit)


def test_etat_ecrit_librement():
    assert [_condition(x) for x in ("Neuve", "NEUF", "", None, "d'origine", "Occas", "casse", "Adaptée", "مستعمل")] == \
        ["neuf", "neuf", "neuf", "neuf", "origine", "occasion", "occasion", "adaptable", "occasion"]
    with pytest.raises(ValueError, match="état inconnu"):
        _condition("bof")


def test_import_fichiers_reels(client, db):
    h = _owner(client, "0551300001")
    sid = _new_shop(client, h).json()["id"]
    # CSV enregistré par Excel en français : Windows-1252, points-virgules ; deux marques sans référence restent deux
    csv = ("Titre;Famille;Marque_piece;Etat;Prix;En_stock\r\nFiltre à huile;filtre à huile;Mann;Neuve;1 500 DA;oui\r\n"
           "Filtre à huile;filtre à huile;Bosch;neuf;2.500,00;non\r\n;;;;;\r\nBatterie;batterie;;bof;100;oui\r\n").encode("cp1252")
    r = _import(h, sid, csv)
    assert r.status_code == 200, r.text
    assert (r.json()["created"], r.json()["updated"], len(r.json()["errors"])) == (2, 0, 1)
    assert "état inconnu" in r.json()["errors"][0]["error"]
    rows = {p.part_brand: p for p in db.scalars(select(Product).where(Product.shop_id == sid))}
    assert rows["Mann"].title == "Filtre à huile" and rows["Mann"].price == 1500 and rows["Mann"].in_stock
    assert rows["Bosch"].price == 2500 and not rows["Bosch"].in_stock and rows["Bosch"].condition == "neuf"
    # Le même fichier une seconde fois : prix mis à jour, aucun doublon
    r = _import(h, sid, csv.replace(b"1 500 DA", b"1 700 DA"))
    assert (r.json()["created"], r.json()["updated"]) == (0, 2)
    db.expire_all()
    assert db.scalar(select(func.count()).select_from(Product).where(Product.shop_id == sid)) == 2
    assert db.scalar(select(Product.price).where(Product.shop_id == sid, Product.part_brand == "Mann")) == 1700


def test_import_une_colonne_et_fichiers_refuses(client):
    h = _owner(client, "0551300002")
    sid = _new_shop(client, h).json()["id"]
    r = _import(h, sid, "Titre\nPlaquettes avant\n".encode())
    assert r.status_code == 200 and r.json()["created"] == 1
    vide = io.BytesIO()
    Workbook().save(vide)
    for content, name, texte in [
        (b"", "vide.csv", "vide"), (vide.getvalue(), "vide.xlsx", "vide"), ("Titre;Prix\n".encode(), "titres.csv", "vide"),
        (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\0" * 600, "ancien.xls", ".xlsx"),
        (b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR", "photo.csv", "ni un tableau"),
        ("Couleur;Taille\nrouge;3\n".encode(), "autre.csv", "Titre")]:
        r = _import(h, sid, content, name)
        assert r.status_code == 422 and texte in r.json()["detail"], (name, r.status_code, r.text)


# --- 15 et 16. Fiches des magasins, liens inconnus ----------------------------------------------------------------

def test_fiche_magasin_valeurs_refusees_avec_un_message(client):
    h = _owner(client, "0551300003")
    for bad, texte in [({"name": "   "}, "nom du magasin"), ({"address": "a" * 5000}, ""), ({"brand_ids": [999999]}, "Marque"),
                       ({"category_ids": [999999]}, "Famille"), ({"commune_id": 999999}, "Commune"),
                       ({"opening": {"days": ["lundi"], "from": "08:00", "to": "18:00"}}, "Horaires"),
                       ({"opening": {"days": [0], "from": 8, "to": None}}, "Horaires"),
                       ({"opening": {"days": 3, "from": "08:00", "to": "18:00"}}, "Horaires"),
                       ({"opening": {"days": [0], "from": "08:00", "to": "18:00", "break": "midi"}}, "Horaires"),
                       ({"phone": "041 12"}, "Numéro")]:
        r = _new_shop(client, h, **bad)
        assert r.status_code == 422, (bad, r.status_code, r.text)
        assert texte in r.text and "déjà" not in r.text, (bad, r.text)
    r = _new_shop(client, h, photo_url="https://exemple.invalid/photo.jpg")
    assert r.status_code == 201 and not r.json().get("photo_url")   # jamais une image d'un autre site
    sid = r.json()["id"]
    for bad in ({"name": ""}, {"name": None}, {"commune_id": 999999}, {"address": "a" * 5000}):
        assert SAFE.patch(f"{API}/shops/{sid}", headers=h, json=bad).status_code == 422, bad


def test_magasin_avec_un_telephone_fixe(client):
    h = _owner(client, "0551300004")
    r = _new_shop(client, h, phone="041 33 12 34")
    assert r.status_code == 201 and r.json()["phone"] == "+21341331234" and r.json()["whatsapp"] is None
    assert _new_shop(client, h, phone="041331234").status_code == 409                       # le même numéro
    assert _new_shop(client, h, phone="0551300014", whatsapp="041331235").status_code == 422   # pas de WhatsApp sur un fixe


def test_elements_inconnus_jamais_d_erreur_500(client, db):
    shop = db.scalar(select(Shop).where(Shop.status.in_(("verified", "claimed"))))
    cat = db.scalar(select(PartCategory).where(PartCategory.slug == "batterie"))
    r = SAFE.post(f"{API}/contact-events", json={"shop_id": shop.id, "channel": "call", "category_id": 999999,
                                                 "variant_id": 999999, "session_id": 999999})
    assert r.status_code == 201   # le contact compte, sans la pièce inconnue
    ev = db.get(ContactEvent, r.json()["id"])
    assert ev.category_id is None and ev.variant_id is None and ev.session_id is None
    assert SAFE.post(f"{API}/part-requests", json={"category_id": cat.id, "variant_id": 999999}).status_code == 404
    assert SAFE.post(f"{API}/part-requests", json={"category_id": cat.id, "session_id": 999999}).status_code == 201
    big = 10**25
    for path in (f"/shops/{big}", f"/diagnosis/{big}", f"/prices/{big}", f"/shops/{big}/products"):
        assert SAFE.get(f"{API}{path}").status_code in (404, 422), path
    assert SAFE.post(f"{API}/contact-events", json={"shop_id": big, "channel": "call"}).status_code in (404, 422)


# --- 14. Filtre « neuf » ------------------------------------------------------------------------------------------

def test_filtre_neuf_garde_les_pieces_d_origine(client, db):
    cat = db.scalar(select(PartCategory).where(PartCategory.slug == "alternateur"))
    s = Shop(name="Origine seulement", lat=35.7, lng=-0.63, status="verified", source="terrain", verified_at=NOW)
    db.add(s)
    db.flush()
    db.add(Product(shop_id=s.id, category_id=cat.id, title="Alternateur d'origine", condition="origine", price=9000, in_stock=True))
    db.commit()
    rows = client.get(f"{API}/shops/recommend", params={"category_id": cat.id, "condition": "neuf"}).json()
    assert next(x for x in rows if x["id"] == s.id)["offer"]["condition"] == "origine"


# --- 18. Suppression du compte --------------------------------------------------------------------------------------

def test_suppression_du_compte_demande_le_mot_de_passe(client, db):
    pw = "effacer-1234"
    r = client.post(f"{API}/auth/register", json={"phone": "0551300005", "first_name": "Test", "last_name": "Gerant",
                                                  "password": pw, "consent": True, "role": "shop_owner", "commune_id": oran_commune()})
    assert r.status_code in (200, 201), r.text
    h = {"Authorization": f"Bearer {r.json()['token']}"}
    perso = _new_shop(client, h, name="Fiche au numéro du gérant").json()["id"]
    fixe = _new_shop(client, h, name="Fiche au numéro du magasin", phone="041551234", whatsapp="0551300005").json()["id"]
    for sid in (perso, fixe):
        db.get(Shop, sid).status = "claimed"
    db.commit()
    assert client.delete(f"{API}/auth/me", headers=h).status_code == 403
    assert client.request("DELETE", f"{API}/auth/me", headers=h, json={"password": "faux-faux"}).status_code == 403
    assert client.get(f"{API}/auth/me", headers=h).status_code == 200                    # rien n'a été effacé
    assert client.request("DELETE", f"{API}/auth/me", headers=h, json={"password": pw}).status_code == 204
    db.expire_all()
    a, b = db.get(Shop, perso), db.get(Shop, fixe)
    assert (a.phone, a.whatsapp, a.status, a.owner_user_id) == (None, None, "draft", None)   # plus jamais montrée avec son numéro
    assert (b.phone, b.whatsapp, b.status) == ("+21341551234", None, "verified")


# --- 23. Plusieurs clients à la même adresse --------------------------------------------------------------------------

class _Req:
    def __init__(self, ip, device=None):
        self.client = type("C", (), {"host": ip})()
        self.headers = {"x-dalil-device": device} if device else {}
        self.scope = {}


def test_limite_par_appareil_et_plafond_par_adresse():
    lim = RateLimiter(3, shared=4, name="essai")
    a, b = "appareil-0000000000a", "appareil-0000000000b"
    assert [lim.allowed(_Req("41.0.0.1", a)) for _ in range(4)] == [True, True, True, False]
    assert lim.allowed(_Req("41.0.0.1", b))                          # un autre client du même opérateur n'est pas bloqué
    # Un numéro d'appareil inventé à chaque requête ne fait pas sauter le plafond de l'adresse (3 x 4)
    lim = RateLimiter(3, shared=4, name="essai2")
    assert sum(lim.allowed(_Req("41.0.0.2", f"appareil-invente-{i:04d}")) for i in range(40)) == 12
    lim = RateLimiter(3, shared=4, name="essai3")
    assert sum(lim.allowed(_Req("41.0.0.3")) for _ in range(10)) == 3   # sans numéro d'appareil : limite simple
    assert sum(RateLimiter(3, name="sms").allowed(_Req("41.0.0.4", f"appareil-invente-{i:04d}")) for i in range(10)) <= 10


def test_limite_sms_ne_depend_jamais_de_l_appareil():
    lim = RateLimiter(3, name="sms-essai")
    assert sum(lim.allowed(_Req("41.0.0.5", f"appareil-invente-{i:04d}")) for i in range(10)) == 3


def test_client_reconnu_par_son_appareil(client, db):
    shop = Shop(name="Magasin de deux clients", lat=35.7, lng=-0.63, status="verified", source="terrain", verified_at=NOW)
    db.add(shop)
    db.commit()
    cat = db.scalar(select(PartCategory).where(PartCategory.slug == "batterie"))

    def at(ip, device):
        return TestClient(app, client=(ip, 50000), headers={"X-Dalil-Device": device})
    a, b = "client-aaaaaaaaaaaaaaaa", "client-bbbbbbbbbbbbbbbb"
    assert at("41.1.1.1", a).post(f"{API}/contact-events", json={"shop_id": shop.id, "channel": "call"}).status_code == 201
    body = {"shop_id": shop.id, "category_id": cat.id, "part_found": True}
    # Même adresse, autre client qui n'a rien demandé au magasin : retour gardé, jamais « vérifié »
    at("41.1.1.1", b).post(f"{API}/feedback", json=body)
    assert shop_reviews.verified_feedback(db, shop.id) == []
    # Le client a changé d'adresse (réseau mobile) : reconnu
    at("41.2.2.2", a).post(f"{API}/feedback", json=body)
    db.expire_all()
    assert len(shop_reviews.verified_feedback(db, shop.id)) == 1


def test_empreintes():
    assert same_address("1234567890abcdef") == "12345678" and client_key("1234567890abcdef") == "90abcdef"
    assert client_key("ancien") == "ancien" and client_key(None) is None


# --- 19 et 20. Entretien et voitures ------------------------------------------------------------------------------

def _car(db, fuel, plate, **kw):
    v = db.scalar(select(VehicleVariant).where(VehicleVariant.fuel == fuel)) if fuel else None
    u = User(phone=f"test-{plate}", role="driver")
    db.add(u)
    db.flush()
    car = UserVehicle(user_id=u.id, plate=plate, variant_id=v.id if v else None, label=None if v else "Voiture", **kw)
    db.add(car)
    db.commit()
    return car


def test_entretien_selon_le_carburant(db):
    def items(fuel, plate):
        return {x["item"]: x for x in maintenance.schedule(db, _car(db, fuel, plate))}
    for i, fuel in enumerate(("essence", "gpl", "hybride")):
        got = items(fuel, f"990011153{i}")
        assert "bougies" in got and "filtre-carburant" not in got and got["bougies"]["if_fuel"] is None, fuel
    got = items("diesel", "9900111534")
    assert "bougies" not in got and "filtre-carburant" in got
    for fuel, plate in (("inconnu", "9900111535"), (None, "9900111536")):
        got = items(fuel, plate)
        assert "si essence" in got["bougies"]["name"] and "si diesel" in got["filtre-carburant"]["name"], fuel
    got = items("electrique", "9900111537")
    assert not {"vidange", "bougies", "filtre-carburant", "distribution", "filtre-air"} & set(got) and "plaquettes" in got


def test_voiture_valeurs_impossibles_refusees(client):
    h = login(client, "0551300006")
    car = {"plate": "45001-115-31", "label": "Clio", "year": 2015, "mileage_km": 90000}
    for bad in ({"year": 2100}, {"plate": "45001-115-99"}, {"plate": "45001-115-70"}, {"plate": "45001-115-00"}):
        assert client.post(f"{API}/me/vehicles", headers=h, json={**car, **bad}).status_code == 422, bad
    vid = client.post(f"{API}/me/vehicles", headers=h, json=car).json()["id"]
    url = f"{API}/me/vehicles/{vid}"
    r = client.patch(url, headers=h, json={"mileage_km": 9000})
    assert r.status_code == 409 and r.json()["detail"]["code"] == "mileage_lower"
    assert client.patch(url, headers=h, json={"mileage_km": 9000, "mileage_confirmed": True}).json()["mileage_km"] == 9000
    assert client.patch(url, headers=h, json={"mileage_km": 91000}).status_code == 200
    for d in ("1900-01-01", "2005-01-01"):   # avant la voiture (2015)
        assert client.post(f"{url}/maintenance", headers=h, json={"items": ["vidange"], "done_on": d}).status_code == 422
    assert client.post(f"{url}/maintenance", headers=h, json={"items": ["vidange"], "done_on": "2020-01-01"}).status_code == 201
    fill = {"km": 91500, "liters": 40}
    assert client.post(f"{url}/fuel", headers=h, json={**fill, "price": 1}).status_code == 422
    assert client.post(f"{url}/fuel", headers=h, json={**fill, "price": 1840}).status_code == 201
