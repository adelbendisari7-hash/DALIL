"""« En panne sur la route » : dépanneurs puis garages, ouverts d'abord, puis les plus proches ; fiches vérifiées seules."""
from datetime import datetime, timezone

from app.models import Shop

API = "/api/v1"
ALL_DAY = {"days": [0, 1, 2, 3, 4, 5, 6], "from": "00:00", "to": "23:59"}
NEVER = {"days": [], "from": "08:00", "to": "18:00"}


def test_depanneurs_et_garages_proches(client, db):
    now = datetime.now(timezone.utc)
    rows = [
        # (nom, spécialités, statut, horaires, position)
        ("Test Dépanneur loin ouvert", ["depannage"], "verified", ALL_DAY, (35.80, -0.60)),
        ("Test Dépanneur proche fermé", ["depannage", "mecanique-generale"], "verified", NEVER, (35.70, -0.63)),
        ("Test Dépanneur brouillon", ["depannage"], "draft", ALL_DAY, (35.70, -0.63)),
        ("Test Garage proche ouvert", ["freinage-suspension"], "verified", ALL_DAY, (35.701, -0.631)),
    ]
    for i, (name, spec, status, opening, (lat, lng)) in enumerate(rows):
        db.add(Shop(name=name, phone=f"+21355099{i:04d}", lat=lat, lng=lng, opening=opening, shop_type="garage",
                    specialties=spec, status=status, verified_at=now))
    db.commit()

    r = client.get(f"{API}/roadside", params={"lat": 35.70, "lng": -0.63}).json()
    tow = [g["name"] for g in r["towing"] if g["name"].startswith("Test")]
    assert tow == ["Test Dépanneur loin ouvert", "Test Dépanneur proche fermé"]       # ouvert d'abord ; brouillon absent
    assert r["towing"][0]["open_status"]["open"] is True and r["towing"][0]["distance_km"] > 5
    garages = [g["name"] for g in r["garages"]]
    assert "Test Garage proche ouvert" in garages and not any("Dépanneur" in n for n in garages)   # une seule fois
    assert len(r["towing"]) <= 5 and len(r["garages"]) <= 5

    # Sans position : la liste vient quand même (ouverts d'abord), sans distance
    r = client.get(f"{API}/roadside").json()
    assert r["towing"] and all(g["distance_km"] is None for g in r["towing"])
    assert client.get(f"{API}/roadside", params={"lat": 200, "lng": 0}).status_code == 422
