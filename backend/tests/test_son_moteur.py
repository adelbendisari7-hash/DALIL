"""Son du moteur : empreinte de la voiture en bon état, puis contrôle (sifflement, claquements, ratés repérés ; le même
moteur enregistré plus fort reste normal). Sons synthétiques : un moteur 4 cylindres au ralenti et ses défauts."""
import io
import wave

import numpy as np
from sqlalchemy import select

from app.models import VehicleSoundCheck, VehicleVariant
from app.services import engine_sound as es

from .conftest import login

API = "/api/v1"


def _wav(x, sr=16000) -> bytes:
    b = io.BytesIO()
    with wave.open(b, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
    return b.getvalue()


def moteur(seed, dur=12, sr=16000, gain=0.3, sifflement=0.0, claquements=0.0, rates=0.0) -> bytes:
    r = np.random.default_rng(seed)
    t = np.arange(int(dur * sr)) / sr
    f0 = 25 * (1 + r.normal(0, 0.01))           # 750 tr/min, 4 cylindres
    x = sum((0.5 / k) * np.sin(2 * np.pi * f0 * k * t + r.uniform(0, 6)) for k in range(1, 30))
    x = x * (1 + 0.05 * np.sin(2 * np.pi * 0.5 * t)) + 0.05 * r.normal(size=len(t))
    if rates:
        x = x * (1 - rates * (np.sin(2 * np.pi * f0 / 4 * t) > 0.7))
    if sifflement:
        x = x + sifflement * np.sin(2 * np.pi * 4500 * t)
    if claquements:
        c = np.zeros_like(t)
        c[np.arange(0, len(t), int(sr / 12.5))] = 1
        k = np.exp(-np.arange(200) / 20) * np.sin(2 * np.pi * 1800 * np.arange(200) / sr)
        x = x + claquements * np.convolve(c, k, mode="same")
    return _wav(gain * x / np.abs(x).max(), sr)


def _profil():
    return es.build_profile([es.features(moteur(s)) for s in (1, 2, 3)])


def test_meme_moteur_reste_normal_meme_plus_fort():
    p = _profil()
    assert es.compare(p, es.features(moteur(9)))["verdict"] == "normal"
    assert es.compare(p, es.features(moteur(9, gain=0.6)))["verdict"] == "normal"   # téléphone plus près


def test_defauts_reperes_et_situes():
    p = _profil()
    r = es.compare(p, es.features(moteur(9, sifflement=0.15)))
    assert r["verdict"] != "normal" and [h["zone"] for h in r["hints"]] == ["aigu"]
    assert "courroie-accessoires" in r["hints"][0]["parts"]
    r = es.compare(p, es.features(moteur(9, claquements=0.8)))
    assert r["verdict"] != "normal" and {"medium", "regularite"} <= {h["zone"] for h in r["hints"]}
    r = es.compare(p, es.features(moteur(9, rates=0.6)))
    assert r["verdict"] != "normal" and "regularite" in {h["zone"] for h in r["hints"]}


def test_controles_de_qualite():
    for data, msg in [(b"pas un wav", "illisible"), (moteur(1, dur=4), "trop court"), (_wav(np.zeros(16000 * 10)), "silencieux"),
                      (_wav(np.sign(np.sin(np.arange(16000 * 10) / 3.0))), "saturé")]:
        try:
            es.features(data)
            raise AssertionError(msg)
        except es.SoundError as e:
            assert msg in str(e)
    assert es.features(moteur(1, sr=44100))["seconds"] == 12.0           # autre fréquence d'échantillonnage


def test_son_par_l_api(client, db):
    h = login(client, "0697250001")
    vid = db.scalar(select(VehicleVariant).order_by(VehicleVariant.id)).id
    cid = client.post(f"{API}/me/vehicles", headers=h, json={"plate": "41077-115-31", "variant_id": vid}).json()["id"]
    base = f"{API}/me/vehicles/{cid}/sound"

    def up(path, data, state="ralenti"):
        return client.post(f"{base}/{path}?state={state}", headers=h, files={"file": ("son.wav", data, "audio/wav")})

    assert up("check", moteur(9)).status_code == 409                       # pas encore d'empreinte
    r = up("reference", moteur(1))
    assert r.status_code == 201 and r.json()["states"]["ralenti"] == {**r.json()["states"]["ralenti"], "takes": 1, "ready": False}
    assert up("reference", moteur(2)).json()["states"]["ralenti"]["ready"] is True
    assert up("reference", moteur(1, dur=3)).status_code == 422             # trop court : refusé, rien n'est ajouté
    assert up("reference", moteur(1), state="turbo").status_code == 422
    ok = up("check", moteur(9)).json()
    assert ok["verdict"] == "normal" and ok["hints"] == []
    bad = up("check", moteur(9, sifflement=0.15)).json()
    assert bad["verdict"] != "normal" and bad["hints"][0]["zone"] == "aigu"
    st = client.get(base, headers=h).json()["states"]
    assert st["ralenti"]["takes"] == 2 and [c["verdict"] for c in st["ralenti"]["checks"]][0] == bad["verdict"]
    assert st["accelere"] == {**st["accelere"], "takes": 0, "ready": False, "checks": []}
    # Un autre client ne voit ni ne touche cette voiture
    h2 = login(client, "0697250002")
    assert client.get(base, headers=h2).status_code == 404
    # Recommencer l'empreinte ; supprimer la voiture efface ses contrôles
    assert client.delete(f"{base}/reference?state=ralenti", headers=h).status_code == 204
    assert client.get(base, headers=h).json()["states"]["ralenti"]["takes"] == 0
    assert client.delete(f"{API}/me/vehicles/{cid}", headers=h).status_code == 204
    assert db.scalar(select(VehicleSoundCheck).where(VehicleSoundCheck.user_vehicle_id == cid)) is None


def test_modele_general_par_l_api(client, db, monkeypatch):
    """Avec le modèle général (remplacé ici par un faux) : prise refusée si on n'entend pas le moteur, « ça ressemble
    à » quand le son a changé, avis général sans empreinte. Sans modèle, /listen répond 503."""
    from app.services import engine_sound_model as esm
    h = login(client, "0697250003")
    vid = db.scalar(select(VehicleVariant).order_by(VehicleVariant.id)).id
    cid = client.post(f"{API}/me/vehicles", headers=h, json={"plate": "41078-115-31", "variant_id": vid}).json()["id"]
    base = f"{API}/me/vehicles/{cid}/sound"

    def up(path, data, state="ralenti"):
        q = f"?state={state}" if path != "listen" else ""
        return client.post(f"{base}/{path}{q}", headers=h, files={"file": ("son.wav", data, "audio/wav")})

    monkeypatch.setattr(esm, "_load", lambda: None)
    assert up("listen", moteur(1)).status_code == 503
    avis = {"moteur": 0.9, "anomalie": 0.1, "anomalie_max": 0.2, "version": "faux", "extraits": 2,
            "types": [{"type": "courroie", "p": 0.7, "text": esm.TYPE_TEXT["courroie"], "parts": ["courroie-accessoires"]},
                      {"type": "autre", "p": 0.2, "text": esm.TYPE_TEXT["autre"], "parts": []}]}
    monkeypatch.setattr(esm, "_load", lambda: {"faux": True})
    monkeypatch.setattr(esm, "analyse", lambda x: dict(avis))
    assert up("listen", moteur(1)).json()["verdict"] == "normal"
    avis["moteur"] = 0.1
    r = up("reference", moteur(1))
    assert r.status_code == 422 and "autre chose que le moteur" in r.json()["detail"]
    assert up("listen", moteur(1)).json()["verdict"] == "pas_moteur"
    avis["moteur"] = 0.9
    assert up("reference", moteur(1)).status_code == 201 and up("reference", moteur(2)).status_code == 201
    avis["anomalie"] = 0.8
    r = up("check", moteur(9, sifflement=0.15)).json()
    assert r["verdict"] != "normal" and r["ressemble"][0]["type"] == "courroie" and r["general"]["anomalie"] == 0.8
    assert "ressemble" not in up("check", moteur(9)).json()          # son inchangé : pas d'avis de ressemblance
    assert up("listen", moteur(1)).json()["verdict"] == "inhabituel"


def test_vrai_modele_general_si_installe(monkeypatch):
    """Le vrai modèle (ml/artifacts/sons/sons_onnx, hors git) : se charge et répond sur une prise de 15 s.
    Sauté là où il n'est pas installé (les autres tests ne le chargent jamais : DALIL_SOUND_MODEL_PATH dans conftest)."""
    import types
    from pathlib import Path

    import pytest

    from app.services import engine_sound_model as esm

    folder = Path(__file__).resolve().parents[2] / "ml" / "artifacts" / "sons" / "sons_onnx"
    if not (folder / "model.onnx").exists():
        pytest.skip("modèle des sons non installé")
    pytest.importorskip("onnxruntime")
    pytest.importorskip("transformers")
    monkeypatch.setattr(esm, "get_settings", lambda: types.SimpleNamespace(sound_model_path=str(folder)))
    monkeypatch.setattr(esm, "_STATE", {})
    assert esm.available()
    g = esm.analyse(es.signal(moteur(7, dur=15)))
    assert g["extraits"] == 3 and g["version"]
    assert 0 <= g["moteur"] <= 1 and 0 <= g["anomalie"] <= g["anomalie_max"] <= 1
    assert len(g["types"]) == 3 and abs(sum(t["p"] for t in g["types"])) <= 1.01
