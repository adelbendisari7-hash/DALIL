"""Phrases réécrites en darija pour l'élève multilingue (ml/preparer_darija.py, ml/preparer_eleve_darija.py)."""
import sys
from collections import Counter
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ml"))
from preparer_darija import choisir  # noqa: E402
from preparer_eleve_darija import lignes, retenir  # noqa: E402


@pytest.mark.parametrize("forme,texte,garde", [
    ("arabe", "الباتري راهي فارغة", True),
    ("arabe", "problème f la batterie", False),           # pas en lettres arabes
    ("arabe", "كود P0300 في الموتور", True),              # un code défaut reste en lettres latines
    ("latin", "el batterie rahi fargha", True),
    ("latin", "الباتري فارغة", False),
    ("latin", "La batterie est vide", False),             # français recopié
    ("standard", "", False),
])
def test_reecriture_gardee_ou_non(forme, texte, garde):
    assert (retenir(forme, texte, "la batterie est vide") is not None) is garde


def test_etiquette_gardee_et_doublon_ecarte():
    r = {"texte": "batterie vide", "cible": {"batterie": 1.0}, "poids": 1.0, "id": "x:1", "jeu": "train"}
    rep = {"arabe": "الباتري فارغة", "latin": "batterie fargha", "standard": "الباتري فارغة"}
    out, bilan = lignes({0: r}, [{"n": 0, **rep}])
    assert [x["origine"] for x in out] == ["dz_arabe", "dz_latin"] and bilan["ar_standard écartée"] == 1
    assert all(x["cible"] == r["cible"] and x["poids"] < 1 for x in out)


def test_choix_equilibre_entre_les_pieces():
    base = [{"id": f"a:{i}", "texte": f"la voiture ne démarre pas {i}", "cible": {"batterie": 1.0}, "poids": 1, "origine": "court"} for i in range(50)]
    base += [{"id": f"b:{i}", "texte": f"volant qui vibre {i}", "cible": {"pneus": 1.0}, "poids": 1, "origine": "resume"} for i in range(3)]
    base += [{**base[0], "texte": "doublon de la même discussion"}]
    c = Counter(max(r["cible"]) for r in choisir(base, 8, par_piece=5))
    assert c == {"batterie": 5, "pneus": 3}
