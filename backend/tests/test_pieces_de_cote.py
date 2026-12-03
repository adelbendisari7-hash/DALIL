"""Pièce mise de côté : le client demande, le magasin confirme puis « retirée » ; refus, annulation, expiration,
limites, vie privée (le magasin voit le prénom et le code, jamais le numéro)."""
from datetime import datetime, timedelta, timezone
from itertools import count

import pytest
from sqlalchemy import select

from app.models import PartCategory, PartHold, Product, Shop

from .conftest import login

API = "/api/v1"
_n = count(1)


def _uid(client, h):
    return client.get(f"{API}/auth/me", headers=h).json()["id"]


@pytest.fixture()
def boutique(client, db):
    n = next(_n)
    gerant = login(client, "0698300001")
    cat = db.scalar(select(PartCategory).where(PartCategory.parent_id.is_not(None)).order_by(PartCategory.id))
    shop = Shop(name="Test Magasin De Côté", phone=f"+2136983001{n:02d}", status="verified", owner_user_id=_uid(client, gerant),
                verified_at=datetime.now(timezone.utc))
    sans_gerant = Shop(name="Test Magasin Sans Gérant", phone=f"+2136983002{n:02d}", status="verified")
    db.add_all([shop, sans_gerant])
    db.flush()
    prods = [Product(shop_id=shop.id, category_id=cat.id, title=f"Test plaquettes {i}", price=4500 + i, in_stock=i != 3)
             for i in range(4)]
    orphan = Product(shop_id=sans_gerant.id, category_id=cat.id, title="Test filtre", price=900)
    db.add_all([*prods, orphan])
    db.commit()
    return {"shop": shop.id, "gerant": gerant, "products": [p.id for p in prods], "orphan": orphan.id}


def test_mise_de_cote_confirmee_puis_retiree(client, db, boutique):
    client_h = login(client, "0698300002")
    client.patch(f"{API}/auth/me", headers=client_h, json={"first_name": "Karim", "last_name": "Test"})
    r = client.post(f"{API}/holds", headers=client_h, json={"product_id": boutique["products"][0], "hours": 4})
    assert r.status_code == 201, r.text
    hold = r.json()
    assert hold["status"] == "pending" and len(hold["code"]) == 4 and hold["price"] == 4500
    assert hold["shop"]["name"] == "Test Magasin De Côté"

    # Côté magasin : compteur, prénom et code, jamais le numéro
    sid, g = boutique["shop"], boutique["gerant"]
    assert client.get(f"{API}/part-requests/pending-count", headers=g).json()["holds"] == 1
    seen = client.get(f"{API}/shops/{sid}/holds", headers=g).json()[0]
    assert seen["client"] == "Karim" and seen["code"] == hold["code"] and "0698300002" not in str(seen)
    assert client.post(f"{API}/shops/{sid}/holds/{hold['id']}", headers=g, json={"action": "collected"}).status_code == 409
    assert client.post(f"{API}/shops/{sid}/holds/{hold['id']}", headers=g, json={"action": "confirm"}).json()["status"] == "confirmed"
    assert client.get(f"{API}/me/holds", headers=client_h).json()[0]["status"] == "confirmed"
    assert client.post(f"{API}/shops/{sid}/holds/{hold['id']}", headers=g, json={"action": "collected"}).json()["status"] == "collected"
    assert client.get(f"{API}/part-requests/pending-count", headers=g).json()["holds"] == 0
    # Un autre client ou un autre magasin n'y touche pas
    autre = login(client, "0698300003")
    assert client.get(f"{API}/shops/{sid}/holds", headers=autre).status_code == 403
    assert client.delete(f"{API}/me/holds/{hold['id']}", headers=autre).status_code == 404


def test_refus_annulation_expiration_et_limites(client, db, boutique):
    h = login(client, "0698300004")
    sid, g, p = boutique["shop"], boutique["gerant"], boutique["products"]
    a = client.post(f"{API}/holds", headers=h, json={"product_id": p[0], "hours": 2}).json()
    assert client.post(f"{API}/holds", headers=h, json={"product_id": p[0]}).status_code == 409        # même produit
    b = client.post(f"{API}/holds", headers=h, json={"product_id": p[1]}).json()
    c = client.post(f"{API}/holds", headers=h, json={"product_id": p[2]}).json()
    assert client.post(f"{API}/holds", headers=h, json={"product_id": boutique["orphan"]}).status_code == 409   # sans gérant
    assert client.post(f"{API}/holds", headers=h, json={"product_id": p[3]}).status_code == 409        # pas en stock
    assert client.post(f"{API}/holds", headers=h, json={"product_id": p[0], "hours": 72}).status_code == 422
    assert client.post(f"{API}/holds", headers=h, json={"product_id": 999999}).status_code == 404

    # Refus du magasin, annulation du client, expiration à l'heure passée
    assert client.post(f"{API}/shops/{sid}/holds/{a['id']}", headers=g, json={"action": "refuse"}).json()["status"] == "refused"
    assert client.delete(f"{API}/me/holds/{b['id']}", headers=h).status_code == 204
    assert client.delete(f"{API}/me/holds/{b['id']}", headers=h).status_code == 409
    row = db.get(PartHold, c["id"])
    row.until = datetime.now(timezone.utc) - timedelta(minutes=1)
    db.commit()
    mine = {x["id"]: x["status"] for x in client.get(f"{API}/me/holds", headers=h).json()}
    assert mine == {a["id"]: "refused", b["id"]: "cancelled", c["id"]: "expired"}
    assert client.post(f"{API}/shops/{sid}/holds/{c['id']}", headers=g, json={"action": "confirm"}).status_code == 409
    # Plus rien en cours : on peut redemander
    assert client.post(f"{API}/holds", headers=h, json={"product_id": p[0]}).status_code == 201
