"""Corrections de l'audit du 24/12/2026, suite : diagnostic (hors sujet, darija, fautes, pièces jamais proposées, codes
OBD), interface en arabe et magasins fictifs."""
import json
import re
from pathlib import Path

import pytest

from app.services.diagnosis import signs
from app.services.diagnosis.darija import fix_typos, to_french
from app.services.translation import localize

API = "/api/v1"
SEED = Path(__file__).resolve().parents[2] / "data" / "seed"


def diag(client, text="", **kw):
    r = client.post(f"{API}/diagnosis", json={"text": text, **kw})
    assert r.status_code == 200, r.text
    return r.json()


@pytest.mark.parametrize("text", ["mon téléphone ne charge plus la batterie", "mon frigo ne refroidit plus", "la machine à laver fuit",
                                  "ma moto ne démarre plus", "le robinet de la cuisine fuit", "recette de couscous",
                                  "comment changer le mot de passe de mon compte", "الثلاجة ما تبردش"])
def test_autre_objet_qu_une_voiture(client, text):
    r = diag(client, text)
    assert r["status"] == "unknown" and not r["causes"] and r["message"] == signs.OTHER_OBJECT
    assert not r["safety"]["do_not_drive"]


@pytest.mark.parametrize("text", ["bruit d'échappement très fort comme une moto", "la voiture fait un bruit de machine à laver",
                                  "mon téléphone ne charge plus dans la voiture"])
def test_comparaison_avec_un_objet_reste_une_panne(text):
    assert not signs.about_another_object(text)


def test_politesse_seule_ne_propose_aucune_piece(client):
    assert not diag(client, "merci beaucoup")["causes"]


def test_darija_et_arabe_gardent_la_couleur_de_la_fumee():
    assert "fumee noire" in to_french("kayen dokhan k7el men l'echapma")[0]
    assert "fumee noire" in to_french("تطلع دخان اسود")[0]
    assert "fumee bleue" in to_french("دخان ازرق من الشكمان")[0]


def test_fautes_courantes_corrigees_sans_toucher_au_reste():
    assert fix_typos("bruit bizar roue avan gauche kan je tourne") == "bruit bizarre roue avant gauche quand je tourne"
    assert to_french("sa chauffe") == ("ça chauffe", "fr")
    correct = "Quand je freine, ça grince à l'avant : sa roue est chaude, l'arrière pas du tout."
    assert fix_typos(correct) == correct


@pytest.mark.parametrize("text,part", [
    ("le frein à main ne tient plus en pente", "frein-a-main"),
    ("le tambour arrière frotte quand je freine", "machoires-frein"),
    ("la voiture penche d'un côté depuis un gros trou", "ressorts"),
    ("le radiateur de chauffage fuit", "radiateur-chauffage"),
    ("la voiture consomme de l'huile, un litre par mois", "joints-queue-soupape"),
    ("fuite de gasoil sous le capot", "durite-carburant"),
    ("l'émetteur d'embrayage fuit", "emetteur-embrayage"),
    ("le volant vibre à 110 depuis le changement de pneus", "equilibrage"),
    ("capteur d'arbre à cames défectueux", "capteur-arbre-came"),
    ("le capteur map est mort", "capteur-pression-admission"),
    ("le capteur de cliquetis est débranché", "capteur-cliquetis"),
    ("le régulateur de pression est en panne", "regulateur-pression"),
    ("le filtre à particules est plein", "filtre-particules"),
])
def test_pieces_jamais_proposees_avant(client, text, part):
    r = diag(client, text)
    assert part in [c["part"]["slug"] for c in r["causes"]], [c["part"]["slug"] for c in r["causes"]]


def test_vibration_au_freinage_n_est_pas_un_equilibrage():
    assert "roues-desequilibrees" not in signs.fault_scores("le volant vibre à 110 quand je freine", {"roues-desequilibrees"})


def test_chaque_piece_a_une_panne_ou_un_code():
    """Aucune pièce de la taxonomie sans panne ni code OBD qui y mène (consommables à part)."""
    faults = json.loads((SEED / "faults.json").read_text(encoding="utf-8"))["faults"]
    codes = json.loads((SEED / "dtc_fr.json").read_text(encoding="utf-8"))["codes"]
    used = {p for f in faults for p in f["parts"]} | {p for c in codes for p in c.get("parts", {})}
    fams = json.loads((SEED / "part_categories.json").read_text(encoding="utf-8"))["families"]
    parts = {c["slug"] for f in fams for c in f["children"]}
    assert used <= parts
    assert parts <= used, sorted(parts - used)


def test_codes_obd_courants_connus_et_forme_des_autres(client):
    r = diag(client, dtc_codes=["P2002", "P0011", "C0035", "U0100", "B1000", "P0999"])
    known = {d["code"]: d["known"] for d in r["dtc"]}
    assert all(known[c] for c in ("P2002", "P0011", "C0035", "U0100")) and not known["B1000"] and not known["P0999"]
    titles = {d["code"]: d["title_fr"] for d in r["dtc"]}
    assert titles["B1000"].startswith("Code propre au constructeur (carrosserie")      # jamais de sens inventé
    assert titles["P0999"].startswith("Code absent de la table de DALIL")


def test_code_inconnu_traduit_en_arabe():
    from app.services.diagnosis.pipeline import unknown_code
    for code in ("P1234", "P3012", "C1200", "B2100", "U1000", "P0999", "C0999", "B0999", "U0999"):
        assert re.search(r"[؀-ۿ]", localize(unknown_code(code))), code


def test_commune_en_arabe_et_nom_du_magasin_intact(client):
    rows = client.get(f"{API}/shops", params={"wilaya": "31"}, headers={"X-Lang": "ar"}).json()
    assert rows and all(re.search(r"[؀-ۿ]", s["commune"]) for s in rows if s["commune"])
    assert localize({"commune": "Oran", "name": "Oran"}) == {"commune": "وهران", "name": "Oran"}


def test_un_magasin_fictif_n_est_jamais_dit_verifie(client):
    demo = [s for s in client.get(f"{API}/shops").json() if s["is_demo"]]
    assert demo and not any(s["verified"] for s in demo)


def test_aujourdhui_est_la_date_de_l_algerie(monkeypatch):
    """Entre minuit et 1 h à Alger, un serveur à l'heure universelle est encore la veille."""
    from datetime import date, datetime, timezone

    from app import clock

    class Minuit(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 12, 24, 23, 30, tzinfo=timezone.utc).astimezone(tz)

    monkeypatch.setattr(clock, "datetime", Minuit)
    assert clock.today_algiers() == date(2026, 12, 25)
