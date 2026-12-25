"""Deuxième avis d'un mécanicien (05/12/2026) : le client envoie son diagnostic, les mécaniciens de sa wilaya le voient
sans rien savoir de lui, le premier qui répond l'emporte ; la réponse devient un vrai exemple candidat."""
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select

from app.export_retours import export
from app.models import Commune, PartCategory, SecondOpinion
from app.services.push import ConsolePush

from .conftest import oran_commune

API = "/api/v1"


def _register(client, phone, role="driver", commune=None, first="Karim"):
    r = client.post(f"{API}/auth/register", json={"first_name": first, "last_name": "Test", "phone": phone,
                                                  "password": "avis-1234-ok", "consent": True,
                                                  "commune_id": commune or oran_commune(), "role": role})
    assert r.status_code == 201, r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}


def _garage_verifie(client, admin_headers, h, commune=None):
    """Garage du mécanicien, vérifié par l'administrateur : sans lui, ni lecture ni réponse (audit du 24/12/2026)."""
    r = client.post(f"{API}/shops", headers=h, json={"name": "Garage avis", "shop_type": "garage",
                                                     "commune_id": commune or oran_commune()})
    assert r.status_code == 201, r.text
    assert client.post(f"{API}/admin/shops/{r.json()['id']}/verify", headers=admin_headers,
                       json={"phone_ok": True, "address_ok": True, "activity_ok": True}).status_code == 200
    return r.json()["id"]


def _other_wilaya_commune(db) -> int:
    return db.scalar(select(Commune.id).where(Commune.wilaya_code != "31").order_by(Commune.id))


def _diag(client, h, text="ma voiture grince quand je freine fort en descente"):
    r = client.post(f"{API}/diagnosis", headers=h, json={"text": text, "mode": "classifier"})
    assert r.status_code == 200, r.text
    assert r.json()["causes"], r.json()
    return r.json()


@pytest.fixture(autouse=True)
def _vide():
    ConsolePush.sent.clear()


def test_demande_reponse_et_confidentialite(client, db, admin_headers):
    driver = _register(client, "0771200001", first="Samir")
    meca = _register(client, "0771200002", role="mechanic")
    loin = _register(client, "0771200003", role="mechanic", commune=_other_wilaya_commune(db))
    _garage_verifie(client, admin_headers, loin, _other_wilaya_commune(db))
    # Se déclarer mécanicien ne suffit pas : garage absent, puis inscrit mais pas encore vérifié
    refus = client.get(f"{API}/mechanic/opinions", headers=meca)
    assert refus.status_code == 403 and refus.json()["detail"]["code"] == "garage_not_verified"
    d = _diag(client, driver)
    sid = d["session_id"]
    # Réservé au compte qui a fait le diagnostic ; jamais sans compte
    assert client.post(f"{API}/diagnosis/{sid}/second-opinion", json={}).status_code == 401
    assert client.post(f"{API}/diagnosis/{sid}/second-opinion", headers=meca, json={}).status_code == 404
    r = client.post(f"{API}/diagnosis/{sid}/second-opinion", headers=driver,
                    json={"question": "  Faut-il changer   les disques ? 0550 12 34 56 "})
    assert r.status_code == 201, r.text
    assert r.json()["status"] == "open" and r.json()["question"].startswith("Faut-il changer les disques")
    assert not [p for p in ConsolePush.sent if "avis" in str(p)]   # aucun mécanicien vérifié à Oran : personne n'est prévenu
    assert client.post(f"{API}/mechanic/opinions/{r.json()['id']}/answer", headers=meca,
                       json={"verdict": "confirm"}).status_code == 403
    _garage_verifie(client, admin_headers, meca)
    # Demander deux fois ne crée pas deux demandes
    assert client.post(f"{API}/diagnosis/{sid}/second-opinion", headers=driver, json={}).json()["id"] == r.json()["id"]
    # Le mécanicien d'Oran voit le cas, sans nom ni numéro ; celui d'une autre wilaya ne le voit pas (moins de 24 h)
    seen = client.get(f"{API}/mechanic/opinions", headers=meca).json()
    case = next(c for c in seen if c["id"] == r.json()["id"])
    assert case["causes"] and case["text"].startswith("ma voiture grince")
    assert "[numéro]" in case["question"] and "0550" not in case["question"]
    assert not {"user_id", "phone", "first_name", "name"} & set(case)
    assert all(c["id"] != case["id"] for c in client.get(f"{API}/mechanic/opinions", headers=loin).json())
    assert client.get(f"{API}/mechanic/opinions", headers=driver).status_code == 403
    # Réponse : une autre cause proposée, ou une pièce ; « confirm » reprend la première cause
    assert client.post(f"{API}/mechanic/opinions/{case['id']}/answer", headers=meca,
                       json={"verdict": "other"}).status_code == 422
    assert client.post(f"{API}/mechanic/opinions/{case['id']}/answer", headers=meca,
                       json={"verdict": "unsure"}).status_code == 422          # une phrase est demandée
    assert client.post(f"{API}/mechanic/opinions/{case['id']}/answer", headers=loin,
                       json={"verdict": "confirm"}).status_code == 404         # pas encore visible pour lui
    ok = client.post(f"{API}/mechanic/opinions/{case['id']}/answer", headers=meca,
                     json={"verdict": "confirm", "note": "Vérifier aussi l'épaisseur des disques"})
    assert ok.status_code == 200, ok.text
    assert ok.json()["fault"] == d["causes"][0]["name"]
    # Le premier qui répond l'emporte
    again = client.post(f"{API}/mechanic/opinions/{case['id']}/answer", headers=loin, json={"verdict": "confirm"})
    assert again.status_code == 409
    # Le client voit la réponse ; repère « nouveau » tant qu'il ne l'a pas lue
    assert client.get(f"{API}/me/alerts", headers=driver).json()["opinions"] == 1
    hist = client.get(f"{API}/me/diagnoses", headers=driver).json()
    assert hist[0]["opinion"] == {"status": "answered", "new": True}
    got = client.get(f"{API}/diagnosis/{sid}/second-opinion", headers=driver).json()["opinion"]
    assert got["verdict"] == "confirm" and got["part"]["name"] == d["causes"][0]["part"]["name"]
    assert got["note"].startswith("Vérifier") and "mechanic_user_id" not in got
    assert client.get(f"{API}/me/alerts", headers=driver).json()["opinions"] == 0
    # Le mécanicien retrouve ses réponses
    assert client.get(f"{API}/mechanic/opinions?status=answered", headers=meca).json()[0]["id"] == case["id"]


def test_autre_piece_export_et_ouverture_a_tous(client, db, admin_headers):
    driver = _register(client, "0771200011")
    loin = _register(client, "0771200012", role="mechanic", commune=_other_wilaya_commune(db))
    _garage_verifie(client, admin_headers, loin, _other_wilaya_commune(db))
    d = _diag(client, driver, "le moteur ne démarre pas le matin, le démarreur tourne lentement")
    sid = d["session_id"]
    op_id = client.post(f"{API}/diagnosis/{sid}/second-opinion", headers=driver, json={}).json()["id"]
    # Sans réponse après 24 h : visible des mécaniciens de toutes les wilayas
    op = db.get(SecondOpinion, op_id)
    op.created_at = datetime.now(timezone.utc) - timedelta(hours=25)
    db.commit()
    assert any(c["id"] == op_id for c in client.get(f"{API}/mechanic/opinions", headers=loin).json())
    cat = db.scalar(select(PartCategory).where(PartCategory.slug == "batterie"))
    assert client.post(f"{API}/mechanic/opinions/{op_id}/answer", headers=loin,
                       json={"verdict": "other", "category_id": 999999}).status_code == 422
    r = client.post(f"{API}/mechanic/opinions/{op_id}/answer", headers=loin,
                    json={"verdict": "other", "category_id": cat.id, "note": "Batterie à tester"})
    assert r.status_code == 200, r.text
    db.expire_all()
    rows, stats = export(db)
    row = next(x for x in rows if x["id"] == f"avis:{op_id}")
    assert row["part"] == "batterie" and row["correct"] is False and row["source"] == "avis_mecanicien"
    assert row["verifie"] is False and stats["avis_mecaniciens"] >= 1


def test_limites_et_annulation(client, db, admin_headers):
    driver = _register(client, "0771200021")
    meca = _register(client, "0771200022", role="mechanic")
    _garage_verifie(client, admin_headers, meca)
    sessions = [_diag(client, driver)["session_id"] for _ in range(4)]
    for sid in sessions[:3]:
        assert client.post(f"{API}/diagnosis/{sid}/second-opinion", headers=driver, json={}).status_code == 201
    assert client.post(f"{API}/diagnosis/{sessions[3]}/second-opinion", headers=driver, json={}).status_code == 429
    # Annuler libère une place ; une demande annulée n'est plus proposée aux mécaniciens
    assert client.delete(f"{API}/diagnosis/{sessions[0]}/second-opinion", headers=driver).status_code == 204
    assert client.delete(f"{API}/diagnosis/{sessions[0]}/second-opinion", headers=driver).status_code == 409
    assert client.get(f"{API}/diagnosis/{sessions[0]}/second-opinion", headers=driver).json() == {"opinion": None}
    ids = {c["id"] for c in client.get(f"{API}/mechanic/opinions", headers=meca).json()}
    first = db.scalar(select(SecondOpinion).where(SecondOpinion.session_id == sessions[0]))
    assert first.id not in ids
    assert client.post(f"{API}/diagnosis/{sessions[3]}/second-opinion", headers=driver, json={}).status_code == 201
    # Un mécanicien ne répond pas à sa propre demande
    own = _diag(client, meca)["session_id"]
    own_id = client.post(f"{API}/diagnosis/{own}/second-opinion", headers=meca, json={}).json()["id"]
    assert own_id not in {c["id"] for c in client.get(f"{API}/mechanic/opinions", headers=meca).json()}
    # Suppression du compte : ses demandes disparaissent
    assert client.request("DELETE", f"{API}/auth/me", headers=driver, json={"password": "avis-1234-ok"}).status_code == 204
    db.expire_all()
    assert not db.scalars(select(SecondOpinion).where(SecondOpinion.session_id.in_(sessions))).all()
