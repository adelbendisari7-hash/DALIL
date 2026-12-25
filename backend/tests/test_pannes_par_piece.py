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


# 25/12/2026 : 24 pièces relevées dans les causes réelles des forums, absentes de la liste jusque-là
@pytest.mark.parametrize("texte,panne", [
    ("le ventilateur de chauffage ne marche qu'à fond", "ventilation-habitacle-hs"),
    ("la ventilation ne marche plus dans la voiture", "ventilation-habitacle-hs"),
    ("le neiman est bloqué", "neiman-hs"),
    ("la clé ne tourne plus dans le contact", "neiman-hs"),
    ("anti-démarrage activé", "antidemarrage-defaut"),
    ("la clé n'est pas reconnue", "antidemarrage-defaut"),
    ("le garagiste accuse le calculateur", "calculateur-defaut"),
    ("le compteur ne marche plus", "compteur-hs"),
    ("capteur de vitesse à changer ?", "capteur-vitesse-hs"),
    ("le comodo est mort", "commodo-hs"),
    ("la porte arrière ne s'ouvre plus", "serrure-hs"),
    ("la vitre conducteur ne remonte plus", "leve-vitre-hs"),
    ("les essuie-glaces ne marchent plus", "essuie-glace-hs"),
    ("les feux stop restent allumés", "contacteur-frein-hs"),
    ("la pédale de frein est très dure", "servofrein-hs"),
    ("bloc ABS mort d'après la valise", "bloc-abs-hs"),
    ("jeu dans la colonne de direction", "direction-electrique-hs"),
    ("la jauge à essence reste à zéro", "jauge-carburant-hs"),
    ("une durite de turbo est fendue", "durite-air-percee"),
    ("électrovanne de turbo à changer", "electrovanne-hs"),
    ("le carburateur est encrassé", "carburateur-encrasse"),
    ("fils de bougie usés", "allumeur-hs"),
    ("la poulie damper est voilée", "poulie-damper-hs"),
    ("le levier de vitesse bouge dans le vide", "commande-vitesses-hs"),
    ("sonde de pression d'huile qui fuit", "capteur-pression-huile-hs"),
    ("fuite au joint spi", "fuite-huile-bas-moteur"),
    ("une bielle coulée", "moteur-interne-hs"),
])
def test_piece_ajoutee_reconnue(texte, panne):
    assert panne in signs.fault_scores(texte, SLUGS)


@pytest.mark.parametrize("texte,panne", [
    ("quand je tourne la clé rien ne se passe", "neiman-hs"),
    ("elle a 180000 km au compteur et fume noir", "compteur-hs"),
    ("les voyants du tableau de bord s'allument", "compteur-hs"),
    ("capteur d'arbre à cames en défaut", "moteur-interne-hs"),
    ("joint de cache-culbuteurs qui fuit", "moteur-interne-hs"),
    ("électrovanne de chauffage bloquée", "electrovanne-hs"),
    ("calculateur d'airbag en défaut", "calculateur-defaut"),
    ("prise d'air sur le circuit de gasoil", "durite-air-percee"),
    ("le contacteur de frein à main", "contacteur-frein-hs"),
    ("le levier de vitesse vibre un peu", "commande-vitesses-hs"),
    ("durite d'eau percée", "durite-air-percee"),
])
def test_piece_ajoutee_sans_fausse_alerte(texte, panne):
    assert panne not in signs.fault_scores(texte, SLUGS)
