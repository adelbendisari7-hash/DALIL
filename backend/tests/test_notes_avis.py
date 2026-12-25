"""Notes en étoiles et avis sur les magasins (05/12/2026) : un avis par compte, « Avis vérifié » après un vrai
contact, texte nettoyé, réponse et signalement du magasin, masquage par l'administrateur, poids dans le classement."""
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select

from app.models import Shop, ShopRating
from app.services import ratings as svc
from app.services.recommendation import ShopSignals, score_shop

from .conftest import oran_commune

API = "/api/v1"
NOW = datetime(2027, 3, 1, tzinfo=timezone.utc)


def _account(client, phone, first="Client"):
    r = client.post(f"{API}/auth/register", json={"first_name": first, "last_name": "Avis", "phone": phone,
                                                  "password": "avis-1234", "consent": True, "commune_id": oran_commune()})
    assert r.status_code == 201, r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}


@pytest.fixture()
def shop(client, db):
    """Magasin vérifié avec son gérant."""
    n = shop.counter = getattr(shop, "counter", 0) + 1
    manager = _account(client, f"07740{n:05d}", "Gérant")
    client.patch(f"{API}/auth/me", headers=manager, json={"role": "shop_owner"})
    sid = client.post(f"{API}/shops", headers=manager, json={"name": f"Avis {n}", "lat": 35.7, "lng": -0.63}).json()["id"]
    db.get(Shop, sid).status = "claimed"
    db.commit()
    return {"id": sid, "manager": manager, "n": n}


def test_un_avis_par_compte_verifie_apres_un_contact(client, shop):
    sid, n = shop["id"], shop["n"]
    karim = _account(client, f"07750{n:05d}", "Karim")
    assert client.put(f"{API}/shops/{sid}/rating", json={"stars": 4}).status_code == 401      # compte exigé
    r = client.put(f"{API}/shops/{sid}/rating", headers=karim, json={"stars": 4, "welcome": 5, "comment": "Bon accueil"})
    assert r.status_code == 200, r.text
    assert r.json()["verified"] is False and r.json()["author"] == "Karim"
    # Il appelle le magasin depuis DALIL, puis corrige son avis : il devient vérifié (même appareil)
    client.post(f"{API}/contact-events", json={"shop_id": sid, "channel": "call"})
    r = client.put(f"{API}/shops/{sid}/rating", headers=karim, json={"stars": 5, "comment": "Pièce trouvée"})
    assert r.json()["verified"] is True and r.json()["stars"] == 5 and r.json()["welcome"] is None
    data = client.get(f"{API}/shops/{sid}/ratings", headers=karim).json()
    assert len(data["ratings"]) == 1 and data["mine"]["stars"] == 5 and data["can_rate"] is True
    assert data["summary"] == {"avg": 5.0, "count": 1, "verified": 1,
                               "distribution": {"1": 0, "2": 0, "3": 0, "4": 0, "5": 1}, "welcome_avg": None}
    assert client.get(f"{API}/shops/{sid}").json()["rating"]["count"] == 1
    # Retirer son avis
    assert client.delete(f"{API}/shops/{sid}/rating", headers=karim).status_code == 204
    assert client.get(f"{API}/shops/{sid}/ratings").json()["summary"]["count"] == 0


def test_validation_et_texte_nettoye(client, shop):
    sid, n = shop["id"], shop["n"]
    h = _account(client, f"07760{n:05d}", "Sara")
    for bad in ({"stars": 0}, {"stars": 6}, {"stars": 3, "welcome": 9}, {"stars": 3, "comment": "x" * 501}):
        assert client.put(f"{API}/shops/{sid}/rating", headers=h, json=bad).status_code == 422
    r = client.put(f"{API}/shops/{sid}/rating", headers=h, json={
        "stars": 2, "comment": "Appelez le 0661 23 45 67, ou ecrivez a moi@exemple.dz, voir www.pieces-pas-cheres.com <b>"})
    text = r.json()["comment"]
    assert "0661" not in text and "@" not in text and "www" not in text and "<" not in text
    assert text.startswith("Appelez le")
    assert client.put(f"{API}/shops/999999/rating", headers=h, json={"stars": 3}).status_code == 404


def test_l_equipe_ne_note_pas_son_magasin_mais_repond_et_signale(client, shop, admin_headers):
    sid, n = shop["id"], shop["n"]
    assert client.put(f"{API}/shops/{sid}/rating", headers=shop["manager"], json={"stars": 5}).status_code == 403
    assert client.get(f"{API}/shops/{sid}/ratings", headers=shop["manager"]).json()["can_rate"] is False
    h = _account(client, f"07770{n:05d}", "Omar")
    rid = client.put(f"{API}/shops/{sid}/rating", headers=h, json={"stars": 1, "comment": "Escrocs"}).json()["id"]
    # Un autre client ne répond pas et ne signale pas à la place du magasin
    assert client.post(f"{API}/shops/{sid}/ratings/{rid}/reply", headers=h, json={"text": "Faux"}).status_code == 403
    r = client.post(f"{API}/shops/{sid}/ratings/{rid}/reply", headers=shop["manager"], json={"text": "Nous sommes désolés."})
    assert r.status_code == 200 and r.json()["reply"] == "Nous sommes désolés."
    assert client.post(f"{API}/shops/{sid}/ratings/{rid}/report", headers=shop["manager"],
                       json={"reason": "Insulte"}).json()["reported"] is True
    staff = client.get(f"{API}/shops/{sid}/ratings/staff", headers=shop["manager"]).json()
    assert staff["ratings"][0]["report_reason"] == "Insulte"
    # L'administrateur masque l'avis : il disparaît de la fiche et de la moyenne
    assert rid in [x["id"] for x in client.get(f"{API}/admin/ratings", headers=admin_headers).json()]
    assert client.get(f"{API}/admin/ratings", headers=h).status_code == 403
    assert client.post(f"{API}/admin/ratings/{rid}/hide", headers=admin_headers, json={"reason": "Injure"}).json()["hidden"]
    public = client.get(f"{API}/shops/{sid}/ratings", headers=h).json()
    assert public["ratings"] == [] and public["summary"]["count"] == 0 and public["mine"]["id"] == rid
    assert rid in [x["id"] for x in client.get(f"{API}/admin/ratings?status=hidden", headers=admin_headers).json()]
    # Signalement rejeté : l'avis revient
    client.post(f"{API}/admin/ratings/{rid}/show", headers=admin_headers)
    assert client.get(f"{API}/shops/{sid}/ratings").json()["summary"]["count"] == 1
    actions = [a["action"] for a in client.get(f"{API}/admin/actions", headers=admin_headers).json()]
    assert "rating.hide" in actions and "rating.show" in actions


def test_limite_par_jour_et_suppression_du_compte(client, shop, db, monkeypatch):
    sid, n = shop["id"], shop["n"]
    h = _account(client, f"07780{n:05d}", "Lina")
    monkeypatch.setattr(svc, "MAX_PER_DAY", 1)
    assert client.put(f"{API}/shops/{sid}/rating", headers=h, json={"stars": 3}).status_code == 200
    assert client.put(f"{API}/shops/{sid}/rating", headers=h, json={"stars": 4}).status_code == 429
    monkeypatch.setattr(svc, "MAX_PER_DAY", 10)
    uid = client.get(f"{API}/auth/me", headers=h).json()["id"]
    assert client.request("DELETE", f"{API}/auth/me", headers=h, json={"password": "avis-1234"}).status_code in (200, 204)
    db.expire_all()
    assert db.scalar(select(ShopRating).where(ShopRating.user_id == uid)) is None


def _sig(i, **kw):
    return ShopSignals(shop_id=i, name=f"M{i}", sells_brand=True, confirmed_at=NOW - timedelta(days=10), **kw)


def test_la_note_compte_un_peu_et_seulement_a_partir_de_trois_avis_verifies():
    plain = score_shop(_sig(1), NOW).score
    two = score_shop(_sig(2, rating_avg=5.0, rating_verified=2), NOW)
    assert two.score == plain and not any("noté" in r for r in two.reasons)     # 2 avis vérifiés : rien ne change
    good = score_shop(_sig(3, rating_avg=4.5, rating_verified=3), NOW)
    bad = score_shop(_sig(4, rating_avg=1.0, rating_verified=12), NOW)
    assert good.score > plain > bad.score
    assert "noté 4,5/5 par 3 clients" in good.reasons
    assert good.score - bad.score <= 0.02 + 1e-9                                # léger : au plus deux points
    # La note ne fait pas passer une marque seule devant une pièce au catalogue
    catalog = score_shop(ShopSignals(shop_id=5, name="M5", catalog=1.0, confirmed_at=NOW - timedelta(days=10)), NOW)
    assert catalog.score > good.score
