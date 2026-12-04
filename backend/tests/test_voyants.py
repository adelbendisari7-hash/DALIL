"""Voyants envoyés au diagnostic comme information à part (03/12/2026) : data/seed/warning_lights.json.

Un voyant touché, même sans texte, désigne ses pannes types ; « clignote » peut changer les pannes et la sûreté ;
les voyants sont gardés avec la session et rejoués quand l'utilisateur répond aux questions."""
import json
from pathlib import Path

import pytest

from app.services.diagnosis.lights import fault_scores, parse, stop_messages

TABLE = json.loads((Path(__file__).resolve().parents[2] / "data" / "seed" / "warning_lights.json").read_text(encoding="utf-8"))["lights"]
FAULTS = {f["slug"] for f in json.loads((Path(__file__).resolve().parents[2] / "data" / "seed" / "faults.json")
                                         .read_text(encoding="utf-8"))["faults"]}


def _main(entry: dict, state: str = "fixe") -> str:
    faults = entry.get("faults_clignote", entry["faults"]) if state == "clignote" else entry["faults"]
    return max(faults, key=faults.get)


def test_la_table_ne_cite_que_des_pannes_connues():
    for lid, entry in TABLE.items():
        for key in ("faults", "faults_clignote"):
            assert set(entry.get(key, {})) <= FAULTS, (lid, key)


def test_lecture_des_voyants_recus():
    lit = parse([{"id": "abs"}, {"id": "abs", "state": "clignote"}, {"id": "inconnu"}, {"id": "pneus", "state": "bizarre"}])
    assert [(x.id, x.state) for x in lit] == [("abs", "fixe"), ("pneus", "fixe")]
    assert stop_messages(parse([{"id": "moteur", "state": "clignote"}]))
    assert not stop_messages(parse([{"id": "moteur"}]))
    assert max(fault_scores(parse([{"id": "pneus", "state": "clignote"}]), FAULTS).items(), key=lambda x: x[1])[0] == "capteur-tpms-hs"


@pytest.mark.parametrize("lid", sorted(TABLE))
def test_un_voyant_seul_mene_a_sa_panne(client, lid):
    r = client.post("/api/v1/diagnosis", json={"text": "", "warning_lights": [{"id": lid}]})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["status"] in ("ok", "clarify"), body
    shown = [c["fault"] for c in body["causes"]]
    # La première cause est l'une des pannes que désigne le voyant ; sa panne principale est dans les trois
    # premières quand elle se détache nettement (température : cinq pannes de poids voisins, le texte départage).
    assert shown and shown[0] in TABLE[lid]["faults"], (lid, shown)
    weights = sorted(TABLE[lid]["faults"].values(), reverse=True)
    if len(weights) == 1 or weights[0] - weights[1] >= 0.2:
        assert _main(TABLE[lid]) in shown, (lid, shown)
    assert body["lights"] == [{"id": lid, "state": "fixe"}]


def test_voyant_moteur_qui_clignote_dit_de_ne_pas_rouler(client):
    fixe = client.post("/api/v1/diagnosis", json={"text": "", "warning_lights": [{"id": "moteur"}]}).json()
    clig = client.post("/api/v1/diagnosis", json={"text": "", "warning_lights": [{"id": "moteur", "state": "clignote"}]}).json()
    assert clig["safety"]["do_not_drive"] is True and "ratés" in clig["safety"]["message"]
    assert "ratés" not in (fixe["safety"]["message"] or "")
    assert clig["causes"][0]["fault"] in ("bobine-hs", "bougies-usees")


def test_voyant_d_alerte_garde_son_conseil_precis(client):
    r = client.post("/api/v1/diagnosis", json={"text": "", "warning_lights": [{"id": "temperature"}]}).json()
    assert r["safety"]["do_not_drive"] is True
    assert r["safety"]["message"].startswith("Température")


def test_voyant_avec_un_texte_en_arabe(client):
    r = client.post("/api/v1/diagnosis", json={"text": "عندي مشكل في السيارة", "warning_lights": [{"id": "abs"}]}).json()
    assert r["causes"] and r["causes"][0]["fault"] == "capteur-abs-hs"


def test_voyants_gardes_quand_on_repond_aux_questions(client):
    first = client.post("/api/v1/diagnosis", json={"text": "bruit", "warning_lights": [{"id": "plaquettes"}]}).json()
    sid = first["session_id"]
    q = (first.get("questions") or [None])[0]
    answers = {q["id"]: 0} if q else {}
    again = client.post(f"/api/v1/diagnosis/{sid}/answers", params={"token": first["access_token"]}, json={"answers": answers}).json()
    assert again["lights"] == [{"id": "plaquettes", "state": "fixe"}]
    assert again["causes"][0]["fault"] == "plaquettes-usees"


def test_etat_de_voyant_invalide_refuse(client):
    r = client.post("/api/v1/diagnosis", json={"text": "", "warning_lights": [{"id": "abs", "state": "rouge"}]})
    assert r.status_code == 422
