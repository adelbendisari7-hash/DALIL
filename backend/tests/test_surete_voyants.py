"""Règle de sûreté du voyant de pression d'huile (ajoutée avec la grille des voyants, 28/11/2026) : rouler sans
pression d'huile casse le moteur ; le simple rappel d'entretien (« vidange », clé) n'est pas un danger."""
import pytest

from app.services.diagnosis.darija import to_french
from app.services.diagnosis.safety import FIRE, FUEL, cleared_systems, danger_kind, text_is_dangerous


@pytest.mark.parametrize("text", [
    "le voyant de pression d'huile rouge s'est allumé", "voyant d'huile allumé en roulant", "la burette rouge clignote",
    "Le voyant de l'huile s'allume dans les virages",
])
def test_voyant_d_huile_dangereux(text):
    assert text_is_dangerous(text)


@pytest.mark.parametrize("text", ["le voyant de vidange (clé) s'est allumé", "il faut faire la vidange, huile noire",
                                  "petite fuite d'huile sous le moteur"])
def test_entretien_pas_dangereux(text):
    assert not text_is_dangerous(text)


def test_diagnostic_du_voyant_d_huile_dit_de_ne_pas_rouler(client):
    r = client.post("/api/v1/diagnosis", json={"text": "le voyant de pression d'huile rouge s'est allumé"}).json()
    assert r["safety"]["do_not_drive"] is True


# --- Audit du 24/12/2026 : dangers sans alerte, et fausses alertes ------------------------------------------

@pytest.mark.parametrize("text", [
    "la voiture prend feu", "il y a des flammes sous le capot", "voyant huile rouge allumé", "ça sent l'essence",
    "ça pue le gasoil dans la voiture", "je sens l'essence dans l'habitacle", "kayen ri7a ta3 l'essence",
    "l'essence coule sous la voiture", "il y a de la fumée qui sort du capot", "la roue bouge, elle va se détacher",
    "la voiture part toute seule à gauche", "pneu éclaté", "le volant ne répond plus", "la pédale devient molle",
    "le moteur chauffe trop", "l'aiguille de température est au max", "elle bouillonne, vapeur sous le capot",
    "loto teskhon bezaf", "الفرامل ما تشدش", "السيارة تسخن بزاف", "mes freins sont bons mais la pédale s'enfonce",
    "j'ai changé les freins et maintenant je freine mal", "au secours ça brûle sous le capot", "il y a le feu dans ma voiture",
    "l'accélérateur reste coincé", "la voiture accélère sans que j'appuie", "les roues bougent quand je les secoue",
    "la voiture ne s'arrête pas quand je freine", "elle ralentit pas quand je freine", "je roule sans freins",
    "les freins sont bons à changer", "la pédale ne remonte pas quand je freine", "mon réservoir est percé et ça goutte", "l'eau bout dans le radiateur", "la voiture ne s'arrête plus",
    "dkhan yokhrej men capot", "tomobile rahi tahra9", "ri7et lessence f tomobile", "النار في الموتور",
    "الدخان يخرج من المحرك", "الحرارة طالعة بزاف", "لامبة الزيت حمرا",
])
def test_danger_alerte(text):
    assert danger_kind(to_french(text)[0])


@pytest.mark.parametrize("text", [
    "les freins vont bien, c'est la clim qui ne marche plus", "bruit de roulement mais pas au freinage",
    "vibrations dans le volant entre 90 et 110 sans freiner", "le chauffage ne chauffe plus dans l'habitacle, il souffle froid",
    "le moteur met très longtemps à chauffer et l'aiguille reste en bas", "la pédale d'embrayage est molle",
    "le feu stop gauche ne marche plus", "perte de puissance, moteur essence", "le moteur consomme trop d'essence",
    "je sens que la voiture manque d'essence", "fumée noire à l'accélération, diesel", "l'aiguille des tours monte dans le rouge",
    "roue de secours manquante", "le moteur chauffe normalement", "le ventilateur du moteur ne s'arrête pas",
    "le moteur cale au feu rouge", "odeur de brûlé quand j'allume la clim", "fumée bleue au pot quand j'accélère", "le volant moteur fait du bruit", "la température ne monte pas",
])
def test_pas_de_fausse_alerte(text):
    assert not text_is_dangerous(text)


def test_systeme_mis_hors_de_cause():
    assert cleared_systems("les freins vont bien, c'est la clim") == {"freinage"}
    assert cleared_systems("le chauffage souffle froid") == {"refroidissement"}
    assert cleared_systems("le chauffage souffle froid et il manque du liquide de refroidissement") == set()
    assert cleared_systems("les freins vont bien mais je freine mal") == set()   # le doute alerte


def test_feu_et_carburant_ont_leur_propre_conseil(client):
    fire = client.post("/api/v1/diagnosis", json={"text": "la voiture prend feu"}).json()
    assert fire["safety"] == {"do_not_drive": True, "message": FIRE} and fire["causes"] == []
    fuel = client.post("/api/v1/diagnosis", json={"text": "ça sent l'essence dans la voiture quand je roule"}).json()
    assert fuel["safety"] == {"do_not_drive": True, "message": FUEL}
    assert fuel.get("urgency") not in ("faible", "moyenne")
