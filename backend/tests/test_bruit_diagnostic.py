"""Bouton « Enregistrer le bruit » de l'accueil : le modèle des sons dit à quoi ressemble le bruit, et ce bruit est
joint au diagnostic comme une information à part (phrase + poids sur les pannes, services/diagnosis/sounds.py).
Le modèle est remplacé par un faux : ces tests ne dépendent pas du modèle installé."""
from sqlalchemy import select

from app.models import DiagnosisSession, VehicleSoundCheck, VehicleVariant
from app.services import engine_sound_model as esm
from app.services.diagnosis import sounds as heard

from .conftest import login
from .test_son_moteur import moteur

API = "/api/v1"


def _avis(moteur_p=0.9, anomalie=0.8, kind="courroie"):
    return {"moteur": moteur_p, "anomalie": anomalie, "anomalie_max": anomalie, "version": "faux", "extraits": 2,
            "types": [{"type": kind, "p": 0.7, "text": esm.TYPE_TEXT[kind], "parts": []},
                      {"type": "rates", "p": 0.2, "text": esm.TYPE_TEXT["rates"], "parts": []},
                      {"type": "autre", "p": 0.1, "text": esm.TYPE_TEXT["autre"], "parts": []}]}


def _faux_modele(monkeypatch, avis):
    monkeypatch.setattr(esm, "_load", lambda: {"faux": True})
    monkeypatch.setattr(esm, "analyse", lambda x: dict(avis))


def _ecouter(client, data, headers=None, q=""):
    return client.post(f"{API}/diagnosis/sound{q}", headers=headers or {}, files={"file": ("bruit.wav", data, "audio/wav")})


def test_table_des_bruits_et_pannes(db):
    from app.models import Fault
    known = set(db.scalars(select(Fault.slug)))
    for kind, entry in heard.sound_table().items():
        assert entry["phrase"] and set(entry["faults"]) <= known, kind
        assert kind in esm.TYPE_TEXT
    # Probabilité faible ignorée, doublon et type inconnu ignorés, deux bruits au plus
    got = heard.parse([{"type": "courroie", "p": 0.7}, {"type": "courroie", "p": 0.5}, {"type": "inconnu", "p": 0.9},
                       {"type": "rates", "p": 0.2}, {"type": "freins", "p": 0.18}, {"type": "autre", "p": 0.05}])
    assert [(s.type, s.p) for s in got] == [("courroie", 0.7), ("rates", 0.2)]


def test_ecouter_sans_compte(client, monkeypatch):
    monkeypatch.setattr(esm, "_load", lambda: None)
    r = _ecouter(client, moteur(1))
    assert r.status_code == 503 and "indisponible" in r.json()["detail"]
    _faux_modele(monkeypatch, _avis())
    r = _ecouter(client, moteur(1)).json()
    assert r["verdict"] == "inhabituel" and r["empreinte"] is None
    assert r["engine_sound"] == [{"type": "courroie", "p": 0.7}, {"type": "rates", "p": 0.2}]
    _faux_modele(monkeypatch, _avis(anomalie=0.1))
    r = _ecouter(client, moteur(1)).json()
    assert r["verdict"] == "normal" and r["engine_sound"] == []
    _faux_modele(monkeypatch, _avis(moteur_p=0.05))
    assert _ecouter(client, moteur(1)).json()["verdict"] == "pas_moteur"
    assert _ecouter(client, moteur(1, dur=3)).status_code == 422                    # trop court
    assert _ecouter(client, moteur(1), q="?user_vehicle_id=1").status_code == 404   # voiture d'un compte, sans compte


def test_bruit_seul_suffit_au_diagnostic_et_compte(client, db):
    r = client.post(f"{API}/diagnosis", json={"engine_sound": [{"type": "courroie", "p": 0.8}]})
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["sound"] == [{"type": "courroie", "p": 0.8}]
    assert d["status"] != "off_topic" and d["causes"][0]["fault"] == "courroie-accessoires-usee"
    sess = db.get(DiagnosisSession, d["session_id"])
    assert sess.engine_sound == [{"type": "courroie", "p": 0.8}]
    # Avec une description : le bruit des ratés fait passer bobine et bougies devant
    base = client.post(f"{API}/diagnosis", json={"text": "la voiture tremble au ralenti et manque de puissance"}).json()
    avec = client.post(f"{API}/diagnosis", json={"text": "la voiture tremble au ralenti et manque de puissance",
                                                 "engine_sound": [{"type": "rates", "p": 0.9}]}).json()
    rang = lambda res: [c["fault"] for c in res["causes"]]
    top = {"bobine-hs", "bougies-usees"}
    assert rang(avec)[0] in top, (rang(base), rang(avec))
    premier = lambda res: min((i for i, f in enumerate(rang(res)) if f in top), default=99)
    assert premier(avec) <= premier(base)
    # Type inconnu : refusé par le format, ou ignoré s'il a le bon format
    assert client.post(f"{API}/diagnosis", json={"engine_sound": [{"type": "Bruit!", "p": 0.5}]}).status_code == 422
    r = client.post(f"{API}/diagnosis", json={"engine_sound": [{"type": "inconnu", "p": 0.5}]})
    assert r.status_code == 200 and r.json()["sound"] == []


def test_avec_empreinte_de_la_voiture(client, db, monkeypatch):
    """Voiture du compte qui a son empreinte : comparaison en plus, contrôle gardé dans l'historique ; même sans modèle."""
    h = login(client, "0697250011")
    vid = db.scalar(select(VehicleVariant).order_by(VehicleVariant.id)).id
    cid = client.post(f"{API}/me/vehicles", headers=h, json={"plate": "41079-115-31", "variant_id": vid}).json()["id"]
    monkeypatch.setattr(esm, "_load", lambda: None)
    for s in (1, 2):
        assert client.post(f"{API}/me/vehicles/{cid}/sound/reference?state=ralenti", headers=h,
                           files={"file": ("son.wav", moteur(s), "audio/wav")}).status_code == 201
    r = _ecouter(client, moteur(9, sifflement=0.15), h, f"?user_vehicle_id={cid}").json()
    assert r["verdict"] is None and r["empreinte"]["verdict"] != "normal"
    assert r["engine_sound"] == [{"type": "autre", "p": 1.0}]       # le son a changé, sans dire à quoi il ressemble
    assert db.scalar(select(VehicleSoundCheck).where(VehicleSoundCheck.user_vehicle_id == cid)) is not None
    _faux_modele(monkeypatch, _avis(anomalie=0.1))
    r = _ecouter(client, moteur(9), h, f"?user_vehicle_id={cid}").json()
    assert r["verdict"] == "normal" and r["empreinte"]["verdict"] == "normal" and r["engine_sound"] == []
    # La voiture d'un autre client : 404
    h2 = login(client, "0697250012")
    assert _ecouter(client, moteur(9), h2, f"?user_vehicle_id={cid}").status_code == 404
