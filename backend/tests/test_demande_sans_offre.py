"""Demande sans offre : recherches à moins de 10 km pour lesquelles aucun catalogue proche ne proposait la pièce."""
from datetime import datetime, timezone

from sqlalchemy import select

from app.models import Brand, Model, PartCategory, Product, SearchEvent, Shop, ShopCategory, VehicleVariant

from .conftest import login

API = "/api/v1"
HERE = (36.50, 2.00)   # loin d'Oran : aucun magasin de démonstration à moins de 10 km


def test_demande_sans_offre_vue_par_le_magasin(client, db):
    gerant = login(client, "0698400001")
    uid = client.get(f"{API}/auth/me", headers=gerant).json()["id"]
    cats = list(db.scalars(select(PartCategory).where(PartCategory.parent_id.is_not(None)).order_by(PartCategory.id).limit(2)))
    shop = Shop(name="Test Magasin Isolé", phone="+213698400099", status="verified", owner_user_id=uid,
                lat=HERE[0], lng=HERE[1], verified_at=datetime.now(timezone.utc))
    db.add(shop)
    db.commit()
    variant = db.scalar(select(VehicleVariant).join(Model).join(Brand).order_by(VehicleVariant.id))
    brand = variant.model.brand.name

    # 3 recherches de la première pièce et 1 de la seconde, à 2 km du magasin ; 1 recherche à 50 km (ignorée)
    near = {"lat": HERE[0] + 0.02, "lng": HERE[1]}
    for _ in range(3):
        client.get(f"{API}/shops/recommend", params={"category_id": cats[0].id, "variant_id": variant.id, **near})
    client.get(f"{API}/shops/recommend", params={"category_id": cats[1].id, **near})
    client.get(f"{API}/shops/recommend", params={"category_id": cats[1].id, "lat": HERE[0] + 0.5, "lng": HERE[1]})
    assert db.scalars(select(SearchEvent.offers).order_by(SearchEvent.id.desc()).limit(5)).all() == [0] * 5

    s = client.get(f"{API}/shops/{shop.id}/stats", headers=gerant).json()
    top = s["unserved"][0]
    assert top["category_id"] == cats[0].id and top["searches"] == 3 and top["brands"] == [brand] and not top["in_catalog"]
    assert {u["category_id"]: u["searches"] for u in s["unserved"]}[cats[1].id] == 1

    # Le magasin ajoute la pièce à son catalogue : la demande suivante a une offre, et la pièce est marquée « au catalogue »
    db.add_all([Product(shop_id=shop.id, category_id=cats[0].id, title="Test pièce", price=1000, in_stock=True),
                ShopCategory(shop_id=shop.id, category_id=cats[0].id)])
    db.commit()
    client.get(f"{API}/shops/recommend", params={"category_id": cats[0].id, **near})
    last = db.scalar(select(SearchEvent).order_by(SearchEvent.id.desc()))
    assert last.offers == 1
    s = client.get(f"{API}/shops/{shop.id}/stats", headers=gerant).json()
    assert next(u for u in s["unserved"] if u["category_id"] == cats[0].id)["in_catalog"] is True
