"""Corrections de l'audit du 24/12/2026 (docs/audit-20261224.md, points 4 à 9) : lien du diagnostic partagé, références
des fiches non vérifiées, retours falsifiés, fusion de deux fiches, prix impossibles."""
from datetime import date, datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.main import app
from app.models import (Base, ContactEvent, Feedback, MaintenanceVisit, PartCategory, PartHold, PartRequest, PricePoint,
                        Product, ProductFitment, RequestResponse, Shop, ShopActivity, ShopBrand, ShopCategory, ShopClaim,
                        ShopEvent, ShopMember, ShopRating, User, UserVehicle, VehicleVariant)
from app.services.shop_merge import LINKS, linked_columns

from .conftest import login

API = "/api/v1"
NOW = datetime.now(timezone.utc)


def _ip(ip: str) -> TestClient:
    return TestClient(app, client=(ip, 50000), raise_server_exceptions=False)


def _shop(db, name, status="verified", **kw):
    s = Shop(name=name, lat=35.70, lng=-0.63, status=status, source="terrain", verified_at=NOW, **kw)
    db.add(s)
    db.commit()
    return s


def _user(db, phone):
    u = User(phone=phone, role="driver")
    db.add(u)
    db.commit()
    return u


def _cat(db, slug="plaquettes-avant"):
    return db.scalar(select(PartCategory).where(PartCategory.slug == slug))


# --- 4. Lien envoyé au mécanicien -------------------------------------------------------------------------------

def test_le_lien_partage_ouvre_le_diagnostic(client):
    d = client.post(f"{API}/diagnosis", json={"text": "ça grince fort quand je freine"}).json()
    url = f"{API}/diagnosis/{d['session_id']}"
    assert _ip("10.9.0.1").get(url).status_code == 404                      # le numéro seul ne suffit jamais
    r = _ip("10.9.0.1").get(url, params={"token": d["access_token"]})
    assert r.status_code == 200 and r.json()["access_token"] == d["access_token"]


# --- 5. Références des fiches non vérifiées ---------------------------------------------------------------------

def test_reference_d_une_fiche_non_verifiee_jamais_montree(client, db):
    shop, cat = _shop(db, "Fiche en attente", status="draft"), _cat(db)
    v = db.scalar(select(VehicleVariant).order_by(VehicleVariant.id))
    p = Product(shop_id=shop.id, title="Plaquettes", category_id=cat.id, oem_ref="FICTIF-ATTENTE-1", in_stock=True, price=1000)
    p.fitments.append(ProductFitment(variant_id=v.id))
    db.add(p)
    db.commit()

    def shown() -> bool:
        d = client.post(f"{API}/diagnosis", json={"text": "bruit de ferraille au freinage", "variant_id": v.id}).json()
        refs = {r["oem_ref"] for c in d["causes"] for r in c["references"]}
        found = {r["oem_ref"] for r in client.get(f"{API}/parts/references", params={"ref": "FICTIF-ATTENTE"}).json()}
        assert ("FICTIF-ATTENTE-1" in refs) == ("FICTIF-ATTENTE-1" in found)
        return bool(found)

    assert not shown()
    shop.status = "claimed"
    db.commit()
    assert shown()


# --- 6. Retours falsifiés ---------------------------------------------------------------------------------------

def test_famille_nouvelle_seulement_apres_trois_clients_qui_ont_contacte_le_magasin(db):
    shop, cat = _shop(db, "Retours"), _cat(db, "batterie")
    body = {"shop_id": shop.id, "category_id": cat.id, "part_found": True}

    def known() -> bool:
        db.expire_all()
        return db.get(ShopCategory, (shop.id, cat.id)) is not None

    for i in range(5):                                                       # sans contact : rien
        assert _ip(f"10.9.1.{i}").post(f"{API}/feedback", json=body).status_code == 201
    assert not known()
    for i in range(3):
        c = _ip(f"10.9.2.{i}")
        c.post(f"{API}/contact-events", json={"shop_id": shop.id, "channel": "call", "category_id": cat.id})
        for _ in range(3):                                                   # répéter ne compte pas
            c.post(f"{API}/feedback", json=body)
        assert known() == (i == 2)


def test_retour_sur_le_diagnostic_d_un_autre(client, db):
    d = client.post(f"{API}/diagnosis", json={"text": "ça grince fort quand je freine"}).json()
    sid, other = d["session_id"], _ip("10.9.3.1")
    assert other.post(f"{API}/feedback", json={"session_id": sid, "diagnosis_correct": False}).status_code == 404
    assert other.post(f"{API}/feedback", json={"session_id": sid, "session_token": "faux", "diagnosis_correct": True}).status_code == 404
    ok = other.post(f"{API}/feedback", json={"session_id": sid, "session_token": d["access_token"], "diagnosis_correct": True})
    assert ok.status_code == 201
    # « Pièce trouvée » : gardé, mais sans le diagnostic d'un autre
    r = other.post(f"{API}/feedback", json={"session_id": sid, "shop_id": _shop(db, "Autre").id, "part_found": True})
    assert r.status_code == 201 and db.get(Feedback, r.json()["id"]).session_id is None


def test_retour_refuse_pour_une_fiche_non_verifiee(client, db):
    shop = _shop(db, "Brouillon", status="draft")
    assert client.post(f"{API}/feedback", json={"shop_id": shop.id, "part_found": True}).status_code == 404


# --- 8. Fusion de deux fiches -----------------------------------------------------------------------------------

def test_fusion_ne_perd_rien(client, db, admin_headers):
    src, dst = _shop(db, "Doublon", landmark="En face de la poste", hours="8h-18h", opening={"days": [0], "from": "08:00", "to": "18:00"}), _shop(db, "Fiche gardée")
    owner, u1, u2 = _user(db, "+213771300001"), _user(db, "+213771300002"), _user(db, "+213771300003")
    src.owner_user_id = owner.id
    cat, v = _cat(db), db.scalar(select(VehicleVariant).order_by(VehicleVariant.id))
    car = UserVehicle(user_id=u1.id, plate="0130011631", variant_id=v.id)
    p = Product(shop_id=src.id, title="Plaquettes", category_id=cat.id, price=4500)
    r1, r2, r3 = (PartRequest(category_id=cat.id) for _ in range(3))
    db.add_all([car, p, r1, r2, r3])
    db.flush()
    old = NOW - timedelta(days=9)
    db.add_all([
        MaintenanceVisit(user_vehicle_id=car.id, done_on=date.today(), shop_id=src.id), ShopClaim(shop_id=src.id, user_id=u1.id),
        ShopActivity(shop_id=src.id, action="x"), ShopEvent(shop_id=src.id, kind="view"),
        ShopBrand(shop_id=src.id, brand_id=v.model.brand_id), ShopCategory(shop_id=src.id, category_id=cat.id),
        PartHold(shop_id=src.id, product_id=p.id, user_id=u1.id, title="P", code="1234", until=NOW),
        ContactEvent(shop_id=src.id, channel="call"), Feedback(shop_id=src.id, part_found=True),
        # Doublons : employé des deux fiches, gérant employé de l'autre, deux notes du même client, même demande
        ShopMember(shop_id=src.id, user_id=u1.id), ShopMember(shop_id=dst.id, user_id=u1.id), ShopMember(shop_id=src.id, user_id=u2.id),
        ShopMember(shop_id=dst.id, user_id=owner.id),
        ShopRating(shop_id=src.id, user_id=u1.id, stars=5, updated_at=NOW), ShopRating(shop_id=dst.id, user_id=u1.id, stars=1, verified=True, updated_at=old),
        ShopRating(shop_id=src.id, user_id=u2.id, stars=4, updated_at=old),
        RequestResponse(request_id=r1.id, shop_id=src.id, available=True, price=900, responded_at=NOW), RequestResponse(request_id=r1.id, shop_id=dst.id),
        RequestResponse(request_id=r2.id, shop_id=src.id), RequestResponse(request_id=r2.id, shop_id=dst.id, available=False, responded_at=NOW),
        RequestResponse(request_id=r3.id, shop_id=src.id),
    ])
    db.commit()
    a, b, points = src.id, dst.id, db.scalar(select(func.count()).select_from(PricePoint).where(PricePoint.shop_id == src.id))
    assert points == 1
    for col in linked_columns():                                             # une table ajoutée plus tard doit être couverte ici
        assert db.scalar(select(func.count()).select_from(col.table).where(col == a)), f"{col} : rien à fusionner dans ce test"

    r = client.post(f"{API}/admin/shops/{a}/merge", params={"into": b}, headers=admin_headers)
    assert r.status_code == 200, r.text
    db.expire_all()
    assert db.get(Shop, a) is None
    for col in linked_columns():
        assert db.scalar(select(func.count()).select_from(col.table).where(col == a)) == 0
        assert db.scalar(select(func.count()).select_from(col.table).where(col == b)) >= 1, f"{col} perdu"
    kept = db.get(Shop, b)
    assert (kept.owner_user_id, kept.landmark, kept.hours, kept.opening["from"]) == (owner.id, "En face de la poste", "8h-18h", "08:00")
    assert sorted(db.scalars(select(ShopMember.user_id).where(ShopMember.shop_id == b))) == sorted([u1.id, u2.id])
    notes = {x.user_id: x for x in db.scalars(select(ShopRating).where(ShopRating.shop_id == b))}
    assert (notes[u1.id].stars, notes[u1.id].verified, notes[u2.id].stars) == (5, True, 4)
    assert notes[u2.id].updated_at.replace(tzinfo=timezone.utc) == old        # la fusion ne rajeunit pas un avis
    ans = {x.request_id: x.available for x in db.scalars(select(RequestResponse).where(RequestResponse.shop_id == b))}
    assert ans == {r1.id: True, r2.id: False, r3.id: None}
    assert db.scalar(select(func.count()).select_from(PricePoint).where(PricePoint.shop_id == b)) == points
    assert LINKS <= set(Base.metadata.tables)


def test_fusion_refusee_entre_deux_gerants(client, db, admin_headers):
    a = _shop(db, "Gérant A", owner_user_id=_user(db, "+213771300011").id)
    b = _shop(db, "Gérant B", owner_user_id=_user(db, "+213771300012").id)
    assert client.post(f"{API}/admin/shops/{a.id}/merge", params={"into": b.id}, headers=admin_headers).status_code == 409
    db.expire_all()
    assert db.get(Shop, a.id) is not None


# --- 9. Prix impossibles ----------------------------------------------------------------------------------------

@pytest.mark.parametrize("bad", ["1e400", "Infinity", "NaN", "-5", "1e15"])
def test_prix_et_position_impossibles_refuses(db, bad):
    c = _ip("10.9.4.1")
    h = {**login(c, "0771300021"), "Content-Type": "application/json"}
    user = db.scalar(select(User).where(User.phone.like("%771300021")))
    user.role = "shop_owner"
    db.commit()
    shop = db.scalar(select(Shop).where(Shop.owner_user_id == user.id)) or _shop(db, "Prix", owner_user_id=user.id)
    raw = f'{{"title": "Batterie", "category_id": {_cat(db).id}, "price": {bad}}}'
    assert c.post(f"{API}/shops/{shop.id}/products", headers=h, content=raw).status_code == 422
    if bad != "-5":
        assert c.patch(f"{API}/shops/{shop.id}", headers=h, content=f'{{"lat": {bad}}}').status_code == 422
    assert c.get(f"{API}/shops/{shop.id}/products").status_code == 200


def test_import_refuse_les_prix_impossibles(db):
    from app.services.imports import import_products
    shop = _shop(db, "Import prix")
    rows = [{"titre": f"Plaquettes {i}", "famille": "plaquettes avant", "prix": p}
            for i, p in enumerate(["inf", "nan", "-5", "1e15", "cher", 4500, "4 500", ""])]
    rep = import_products(db, shop, rows)
    assert [e["line"] for e in rep.errors] == [2, 3, 4, 5, 6] and all("prix" in e["error"] for e in rep.errors)
    assert rep.created == 3
