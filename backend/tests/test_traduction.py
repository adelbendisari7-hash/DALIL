"""Contenu du serveur en arabe (data/seed/traductions_ar.json, services/translation.py, en-tête X-Lang: ar)."""
import json
import re
from pathlib import Path

from app.services.diagnosis import pipeline, safety
from app.services.garages import SPECIALTIES
from app.services.translation import table, translate

SEED = Path(__file__).resolve().parents[2] / "data" / "seed"
ARABIC = re.compile(r"[؀-ۿ]")


def _seed(name: str) -> dict:
    return json.loads((SEED / name).read_text(encoding="utf-8"))


def _french_texts() -> list[str]:
    out: list[str] = []
    faults = _seed("faults.json")
    for f in faults["faults"]:
        out += [f["name_fr"], f["description"]]
    for q in faults["questions"]:
        out += [q["text"]] + [o["label"] for o in q["options"]]
    for fam in _seed("part_categories.json")["families"]:
        out += [fam["name_fr"]] + [c["name_fr"] for c in fam["children"]]
    for light in _seed("warning_lights.json")["lights"].values():
        out += [light[k] for k in ("stop", "stop_clignote") if k in light]
    for it in _seed("maintenance.json")["items"]:
        out += [it["name"], it["why"]]
    for c in _seed("dtc_fr.json")["codes"]:
        out += [c["title_fr"]] + c.get("causes", []) + c.get("symptoms", [])
    out += [v["name"] for v in SPECIALTIES.values()]
    out += [safety.DISCLAIMER, safety.DO_NOT_DRIVE, safety.TOO_SHORT, safety.UNKNOWN, pipeline.AR_NOT_UNDERSTOOD]
    return out


def test_aucun_texte_des_referentiels_n_est_oublie():
    missing = sorted({t for t in _french_texts() if t not in table()})
    assert not missing, f"À traduire dans data/seed/traductions_ar.json : {missing[:10]}"
    assert all(ARABIC.search(v) for v in table().values())


def test_phrases_fabriquees_par_le_serveur():
    assert translate("vend disques de frein") == "يبيع أقراص الفرامل"
    assert translate("vend Renault") == "يبيع Renault"
    assert translate("à 2,4 km") == "على بعد 2,4 كم"
    assert translate("pièce trouvée par 3 client(s)") == "وجد 3 زبون القطعة هنا"
    assert translate("Sam-Jeu 8h-18h (pause 12h-13h30)") == "السبت-الخميس 8h-18h (استراحة 12h-13h30)"
    assert translate("Ouvert, ferme à 18h") == "مفتوح، يغلق على 18h"
    # Un texte écrit par un magasin ou un client n'est jamais touché
    text = "vend des pièces pour toutes les marques depuis 1998"
    assert translate(text) == text
    assert translate("Garage du quartier") == "Garage du quartier"


def test_diagnostic_en_arabe_avec_l_en_tete(client):
    body = {"text": "ça grince quand je freine, bruit de métal"}
    fr = client.post("/api/v1/diagnosis", json=body).json()
    ar = client.post("/api/v1/diagnosis", json=body, headers={"X-Lang": "ar"}).json()
    assert not ARABIC.search(fr["causes"][0]["name"]) and not ARABIC.search(fr["disclaimer"])
    assert ar["causes"][0]["fault"] == fr["causes"][0]["fault"]            # même calcul, autre langue
    assert ARABIC.search(ar["causes"][0]["name"]) and ARABIC.search(ar["causes"][0]["description"])
    assert ARABIC.search(ar["causes"][0]["part"]["name"]) and ARABIC.search(ar["disclaimer"])
    # Relu plus tard dans la même langue (GET /diagnosis/{id})
    again = client.get(f"/api/v1/diagnosis/{ar['session_id']}", headers={"X-Lang": "ar"}).json()
    assert again["causes"][0]["name"] == ar["causes"][0]["name"]


def test_conseil_de_plusieurs_voyants_traduit_en_entier(client):
    lights = [{"id": "huile"}, {"id": "temperature"}]
    r = client.post("/api/v1/diagnosis", json={"text": "", "warning_lights": lights}, headers={"X-Lang": "ar"}).json()
    msg = r["safety"]["message"]
    assert "الزيت" in msg and "الحرارة" in msg and not re.search(r"[A-Za-zéè]{4,}", msg)


def test_familles_de_pieces_en_arabe(client):
    fams = client.get("/api/v1/parts/categories", headers={"X-Lang": "ar"}).json()
    names = [c["name"] for f in fams for c in f["children"]]
    assert names and all(ARABIC.search(n) for n in names)
