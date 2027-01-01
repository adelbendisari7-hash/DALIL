"""Mesure de l'expert (ml/evaluer_expert.py) et masquage des données personnelles avant l'envoi (ml/preparer_expert.py)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ml"))
expert = pytest.importorskip("evaluer_expert")


def test_rang_et_melange():
    e, d = expert.normer([["batterie", 60], ["alternateur", 20]]), {"alternateur": 0.9, "batterie": 0.1}
    assert sum(e.values()) == pytest.approx(1)
    assert expert.rang(e, "batterie") == 1 and expert.rang(d, "batterie") == 2
    assert expert.rang(e, "turbocompresseur") == 99          # pièce jamais citée
    assert expert.rang(expert.meler(e, d, 0.5), "batterie") == 2
    assert expert.rang({"autre": 0.9, "batterie": 0.1}, "batterie") == 1   # « autre » n'est pas une pièce


def test_egalite_departagee_par_l_ordre():
    e = expert.normer([["batterie", 30], ["alternateur", 30]])
    assert (expert.rang(e, "batterie"), expert.rang(e, "alternateur")) == (1, 2)


@pytest.mark.parametrize("texte,cache", [
    ("appelez moi au 06 12 34 56 78 merci", "34 56"),
    ("je m'appelle Karim et ma 206 cale", "Karim"),
    ("écrivez à moi@exemple.fr", "exemple.fr"),
])
def test_rien_de_personnel_dans_les_taches(texte, cache):
    from preparer_expert import propre
    assert cache not in propre(texte)
