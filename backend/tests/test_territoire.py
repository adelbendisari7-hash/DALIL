"""Tout le territoire (05/12/2026) : 69 wilayas, communes, wilaya et commune obligatoires à l'inscription."""
from __future__ import annotations

import json

from sqlalchemy import func, select

from app.models import Commune, Shop, Wilaya
from app.seed import SEED, seed_geo

from .conftest import oran_commune

API = "/api/v1"
STRONG = "Territoire-2026"


def test_les_69_wilayas_avec_leur_carte(client):
    ws = client.get(f"{API}/geo/wilayas").json()
    assert len(ws) == 69 and ws[0]["code"] == "01" and ws[-1]["code"] == "69"
    tlemcen = next(w for w in ws if w["code"] == "13")
    assert tlemcen["nom_fr"] == "Tlemcen" and tlemcen["nom_ar"] == "تلمسان"
    s, w, n, e = tlemcen["bbox"]
    assert s < tlemcen["lat"] < n and w < tlemcen["lng"] < e
    assert {"59", "63", "69"} <= {w["code"] for w in ws}           # nouvelles wilayas de 2026


def test_communes_d_une_wilaya(client):
    tlemcen = client.get(f"{API}/geo/communes", params={"wilaya": "13"}).json()
    assert len(tlemcen) > 40 and all(c["wilaya_code"] == "13" for c in tlemcen)
    assert [c["nom_fr"] for c in tlemcen] == sorted(c["nom_fr"] for c in tlemcen)
    assert any(c["nom_fr"] == "Tlemcen" and c["code"] == "1301" for c in tlemcen)
    # Les communes passées à une nouvelle wilaya n'apparaissent plus dans l'ancienne
    aricha = client.get(f"{API}/geo/communes", params={"wilaya": "63"}).json()
    assert "El Aricha" in {c["nom_fr"] for c in aricha}
    assert "El Aricha" not in {c["nom_fr"] for c in tlemcen}
    assert client.get(f"{API}/geo/communes", params={"wilaya": "70"}).status_code == 404
    assert client.get(f"{API}/geo/communes", params={"wilaya": "x"}).status_code == 422
    # Sans paramètre : Oran (anciennes versions du site)
    assert {c["wilaya_code"] for c in client.get(f"{API}/geo/communes").json()} == {"31"}


def test_inscription_demande_la_commune(client, db):
    base = {"first_name": "Yacine", "last_name": "Tlemcani", "password": STRONG, "consent": True}
    assert client.post(f"{API}/auth/register", json={**base, "phone": "0661800001"}).status_code == 422
    r = client.post(f"{API}/auth/register", json={**base, "phone": "0661800001", "commune_id": 999999})
    assert r.status_code == 422 and "commune" in r.text.lower()
    tlemcen = db.scalar(select(Commune).where(Commune.code == "1301"))
    r = client.post(f"{API}/auth/register", json={**base, "phone": "0661800001", "commune_id": tlemcen.id})
    assert r.status_code == 201, r.text
    place = r.json()["user"]["place"]
    assert place["commune"] == "Tlemcen" and place["wilaya_code"] == "13" and place["wilaya"] == "Tlemcen"
    assert len(place["bbox"]) == 4 and place["lat"] and place["lng"]
    # Changer de commune dans « Mon compte » : la carte suit
    h = {"Authorization": f"Bearer {r.json()['token']}"}
    r = client.patch(f"{API}/auth/me", headers=h, json={"commune_id": oran_commune()})
    assert r.json()["user"]["place"]["wilaya_code"] == "31"


def test_communes_d_oran_recodees_sans_changer_d_identifiant(db):
    """Base d'avant le 05/12/2026 : les 26 communes d'Oran avec leurs codes internes (autre ordre que l'ONS).
    Chaque commune prend son code ONS et garde son identifiant ; rejouer ne change plus rien."""
    data = json.loads((SEED / "geo_algerie.json").read_text(encoding="utf-8"))
    old = {c["code"]: c["nom_fr"] for c in json.loads((SEED / "geo_oran_ancien.json").read_text(encoding="utf-8"))["communes"]}
    by_ons = {db.scalar(select(Commune).where(Commune.code == ons)).id: (code, ons)
              for code, ons in data["anciens_codes_oran"].items()}
    rows = {i: db.get(Commune, i) for i in by_ons}
    for c in rows.values():
        c.code = f"x{c.id}"
    db.flush()
    for i, c in rows.items():
        c.code, c.nom_fr = by_ons[i][0], old[by_ons[i][0]]
    db.flush()
    assert db.scalar(select(Commune).where(Commune.code == "3102")).nom_fr == "Bir El Djir"
    seed_geo(db)
    for i, (_, ons) in by_ons.items():
        assert db.get(Commune, i).code == ons
    assert db.scalar(select(Commune).where(Commune.code == "3103")).nom_fr == "Bir el-Djir"
    n = db.scalar(select(func.count()).select_from(Commune))
    seed_geo(db)
    assert db.scalar(select(func.count()).select_from(Commune)) == n
    db.rollback()


def test_magasins_de_demonstration_dans_la_bonne_commune(db):
    shop = db.scalar(select(Shop).where(Shop.name == "[DÉMO] Peugeot Pièces Bir El Djir"))
    assert db.get(Commune, shop.commune_id).nom_fr == "Bir el-Djir"
    assert db.get(Wilaya, "31").active and db.get(Wilaya, "13").active


def test_admin_filtre_les_magasins_par_wilaya(client, admin_headers):
    oran = client.get(f"{API}/admin/shops", params={"wilaya": "31", "q": "[DÉMO]"}, headers=admin_headers).json()
    assert oran and all("[DÉMO]" in s["name"] for s in oran)
    assert client.get(f"{API}/admin/shops", params={"wilaya": "13", "q": "[DÉMO]"}, headers=admin_headers).json() == []


def test_sans_gps_les_listes_restent_dans_la_wilaya(client, db):
    from app.models import PartCategory
    frein = db.scalar(select(PartCategory).where(PartCategory.slug == "freinage")).id
    oran = client.get(f"{API}/shops/recommend", params={"category_id": frein, "wilaya": "31"}).json()
    assert oran                                                     # magasins de démonstration d'Oran
    assert client.get(f"{API}/shops/recommend", params={"category_id": frein, "wilaya": "13"}).json() == []
    assert client.get(f"{API}/shops", params={"wilaya": "13"}).json() == []
    # Oran : par la commune de la fiche, ou par la position dans le cadre de la wilaya quand la commune manque ;
    # une fiche placée ailleurs (vers Aïn Defla) ou sans position n'y est pas
    oran_ids = {x["id"] for x in client.get(f"{API}/shops", params={"wilaya": "31"}).json()}
    for x in client.get(f"{API}/shops").json():
        shop = db.get(Shop, x["id"])
        if shop.commune_id is not None:
            expected = db.get(Commune, shop.commune_id).wilaya_code == "31"
        else:
            expected = shop.lat is not None and 35.3 < shop.lat < 36.0 and -1.2 < shop.lng < 0.0
        assert (x["id"] in oran_ids) == expected, x["name"]
    assert client.get(f"{API}/garages/recommend", params={"wilaya": "13"}).json() == []
    r = client.get(f"{API}/roadside", params={"wilaya": "13"}).json()
    assert r == {"towing": [], "garages": []}
    assert client.get(f"{API}/shops", params={"wilaya": "Oran"}).status_code == 422
