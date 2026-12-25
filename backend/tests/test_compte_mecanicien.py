"""Compte mécanicien (05/12/2026) : type de compte à l'inscription, voitures des clients (prénom seulement),
historique des diagnostics et des demandes de pièces, demandes faites au nom du garage."""
from sqlalchemy import select

from app.models import Brand, MechanicJob, Model, PartCategory, Shop, ShopBrand, ShopCategory, VehicleVariant

from .conftest import oran_commune

API = "/api/v1"


def _register(client, phone, role="mechanic", first="Mourad"):
    r = client.post(f"{API}/auth/register", json={"first_name": first, "last_name": "Méca", "phone": phone,
                                                  "password": "mecano-1234", "consent": True,
                                                  "commune_id": oran_commune(), "role": role})
    assert r.status_code == 201, r.text
    return r, {"Authorization": f"Bearer {r.json()['token']}"}


def _clio(db):
    model = db.scalar(select(Model).join(Brand).where(Brand.name == "Renault", Model.name == "Clio 4"))
    return db.scalar(select(VehicleVariant).where(VehicleVariant.model_id == model.id))


def test_type_de_compte_a_l_inscription(client):
    r, _ = _register(client, "0761100001")
    assert r.json()["user"]["role"] == "mechanic"
    r, _ = _register(client, "0761100002", role="shop_owner")
    assert r.json()["user"]["role"] == "shop_owner"
    r, _ = _register(client, "0761100003", role="driver")
    assert r.json()["user"]["role"] == "driver"
    bad = client.post(f"{API}/auth/register", json={"first_name": "A", "last_name": "B", "phone": "0761100004",
                                                    "password": "mecano-1234", "consent": True,
                                                    "commune_id": oran_commune(), "role": "admin"})
    assert bad.status_code == 422                                   # jamais administrateur par l'inscription


def test_voitures_des_clients_et_historique(client, db):
    _, h = _register(client, "0761100010")
    clio = _clio(db)
    # Réservé aux mécaniciens
    _, driver = _register(client, "0761100011", role="driver")
    assert client.get(f"{API}/mechanic/jobs", headers=driver).status_code == 403
    assert client.get(f"{API}/mechanic/jobs").status_code == 401
    assert client.post(f"{API}/mechanic/jobs", headers=h, json={"client_first_name": "Ali"}).status_code == 422
    assert client.post(f"{API}/mechanic/jobs", headers=h, json={"plate": "12"}).status_code == 422
    r = client.post(f"{API}/mechanic/jobs", headers=h, json={
        "plate": "12345 115 31", "variant_id": clio.id, "client_first_name": "  Ali  ", "problem": "Bruit au freinage",
        "mileage_km": 120000})
    assert r.status_code == 201, r.text
    job = r.json()
    assert job["plate"] == "12345-115-31" and job["client_first_name"] == "Ali" and job["vehicle"].startswith("Renault Clio 4")
    assert job["status"] == "open" and job["diagnoses"] == 0 and "phone" not in job
    jid = job["id"]
    # Diagnostic pour cette voiture : son modèle est repris, il s'ajoute à l'historique
    d = client.post(f"{API}/diagnosis", headers=h, json={"text": "ça grince quand je freine", "mechanic_job_id": jid})
    assert d.status_code == 200, d.text
    detail = client.get(f"{API}/mechanic/jobs/{jid}", headers=h).json()
    assert detail["diagnoses"] == 1 and detail["last_diagnosis_id"] == d.json()["session_id"]
    assert detail["history"]["diagnoses"][0]["text"].startswith("ça grince")
    # Un autre mécanicien ne voit ni ne rattache rien à cette voiture
    _, other = _register(client, "0761100012", first="Autre")
    assert client.get(f"{API}/mechanic/jobs/{jid}", headers=other).status_code == 404
    assert client.post(f"{API}/diagnosis", headers=other, json={"text": "freins", "mechanic_job_id": jid}).status_code == 404
    assert client.get(f"{API}/mechanic/jobs", headers=other).json() == []
    # Terminer, rouvrir, filtrer
    assert client.patch(f"{API}/mechanic/jobs/{jid}", headers=h, json={"status": "done"}).json()["done_at"]
    assert client.get(f"{API}/mechanic/jobs?status=open", headers=h).json() == []
    assert client.patch(f"{API}/mechanic/jobs/{jid}", headers=h, json={"status": "open", "problem": "Freins faits"}).json()["done_at"] is None
    # Retirer la voiture : le diagnostic reste, sans lien
    assert client.delete(f"{API}/mechanic/jobs/{jid}", headers=h).status_code == 204
    assert client.get(f"{API}/mechanic/jobs/{jid}", headers=h).status_code == 404


def test_demande_de_piece_au_nom_du_garage(client, db):
    r, h = _register(client, "0761100020")
    clio = _clio(db)
    cat = db.scalar(select(PartCategory).where(PartCategory.slug == "plaquettes-avant"))
    # Le garage du mécanicien (fiche de l'espace magasin) ; pas de magasin de pièces avec ce compte
    assert client.post(f"{API}/shops", headers=h, json={"name": "Pièces Mourad", "lat": 35.7, "lng": -0.63}).status_code == 403
    g = client.post(f"{API}/shops", headers=h, json={"name": "Garage Mourad", "shop_type": "garage", "lat": 35.7, "lng": -0.63})
    assert g.status_code == 201, g.text
    assert client.get(f"{API}/mechanic/garage", headers=h).json()["garage"]["name"] == "Garage Mourad"
    # Un magasin qui vend Renault et le freinage, avec son gérant
    _, owner = _register(client, "0761100021", role="shop_owner", first="Gérant")
    sid = client.post(f"{API}/shops", headers=owner, json={"name": "Pièces Méca", "lat": 35.7, "lng": -0.63}).json()["id"]
    shop = db.get(Shop, sid)
    shop.status = "claimed"
    db.add(ShopBrand(shop_id=sid, brand_id=clio.model.brand_id, source="declared"))
    db.add(ShopCategory(shop_id=sid, category_id=cat.parent_id or cat.id, source="declared"))
    db.commit()
    jid = client.post(f"{API}/mechanic/jobs", headers=h, json={"variant_id": clio.id, "client_first_name": "Samir"}).json()["id"]
    req = client.post(f"{API}/part-requests", headers=h, json={"category_id": cat.id, "mechanic_job_id": jid})
    assert req.status_code == 201, req.text
    inbox = client.get(f"{API}/part-requests/inbox", headers=owner).json()
    mine = next(x for x in inbox if x["shop_id"] == sid)
    assert mine["from_garage"] == "Garage Mourad" and mine["vehicle"].startswith("Renault Clio 4")
    assert "Samir" not in str(mine)                                  # le prénom du client reste chez le mécanicien
    detail = client.get(f"{API}/mechanic/jobs/{jid}", headers=h).json()
    assert detail["requests"] == 1 and detail["history"]["requests"][0]["part"] == cat.name_fr
    # Un autre compte ne rattache pas de demande à cette voiture
    _, other = _register(client, "0761100022", first="Autre")
    assert client.post(f"{API}/part-requests", headers=other, json={"category_id": cat.id, "mechanic_job_id": jid}).status_code == 404


def test_suppression_du_compte_efface_les_voitures_des_clients(client, db):
    _, h = _register(client, "0761100030")
    jid = client.post(f"{API}/mechanic/jobs", headers=h, json={"label": "Peugeot 206", "client_first_name": "Nora"}).json()["id"]
    client.post(f"{API}/diagnosis", headers=h, json={"text": "la batterie se décharge", "mechanic_job_id": jid})
    assert client.request("DELETE", f"{API}/auth/me", headers=h, json={"password": "mecano-1234"}).status_code in (200, 204)
    db.expire_all()
    assert db.get(MechanicJob, jid) is None
