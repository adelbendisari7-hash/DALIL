"""Chaque pièce de la liste doit pouvoir être proposée : elle est la pièce principale d'au moins une panne (25/12/2026)."""
import json
from pathlib import Path

import pytest

from app.services.diagnosis import signs

SEED = Path(__file__).resolve().parents[2] / "data" / "seed"
FAULTS = json.loads((SEED / "faults.json").read_text(encoding="utf-8"))["faults"]
SLUGS = {f["slug"] for f in FAULTS}
# déjà proposées avec leur sœur : plaquettes avant, rotules de direction
COUVERTES = {"plaquettes-arriere", "biellettes-direction"}


def test_chaque_piece_a_sa_panne():
    pieces = {c["slug"] for fam in json.loads((SEED / "part_categories.json").read_text(encoding="utf-8"))["families"]
              for c in fam["children"]}
    principales = {max(f["parts"].items(), key=lambda x: x[1])[0] for f in FAULTS}
    assert pieces - principales == COUVERTES
    assert len(SLUGS) == len(FAULTS)


def test_nouvelles_pannes_traduites():
    arabe = json.loads((SEED / "traductions_ar.json").read_text(encoding="utf-8"))["sections"]["pannes"]
    for f in FAULTS:
        assert f["name_fr"] in arabe and f["description"] in arabe, f["slug"]


@pytest.mark.parametrize("texte,panne", [
    ("le garagiste dit que le galet est mort", "galet-tendeur-use"),
    ("une durite d'eau est fendue", "durite-refroidissement-percee"),
    ("les silent blocs sont fatigués", "silentblocs-uses"),
    ("triangle de suspension tordu après un trottoir", "triangle-hs"),
    ("la crémaillère fuit", "cremaillere-hs"),
    ("on m'a parlé du maître-cylindre", "maitre-cylindre-hs"),
    ("plus de compression sur le cylindre 3", "segments-uses"),
    ("le niveau d'huile est trop bas", "manque-huile"),
    ("la coupelle d'amortisseur grince", "coupelle-amortisseur-hs"),
    ("le condenseur est percé", "condenseur-perce"),
    ("le vase d'expansion est fendu", "vase-expansion-fendu"),
])
def test_piece_nommee_reconnue(texte, panne):
    assert panne in signs.fault_scores(texte, SLUGS)


@pytest.mark.parametrize("texte,panne", [
    ("un voyant orange avec un triangle s'allume", "triangle-hs"),
    ("fuite au maître-cylindre d'embrayage", "maitre-cylindre-hs"),
    ("le silent bloc moteur est mort", "silentblocs-uses"),
])
def test_mots_voisins_ignores(texte, panne):
    assert panne not in signs.fault_scores(texte, SLUGS)
