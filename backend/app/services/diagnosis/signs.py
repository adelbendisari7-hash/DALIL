"""Pannes nommées par le texte lui-même, et textes qui ne parlent pas d'une voiture (24/12/2026).

Le classifieur n'a jamais vu d'exemple de certaines pannes (frein à main, ressort cassé, radiateur de chauffage…) : il
ne peut donc pas les proposer. Quand le texte dit clairement la pièce ou un signe qui n'appartient qu'à elle, la table
`data/seed/faults.json` (champ « signs ») le reconnaît ; c'est une composante du classement, comme un voyant allumé.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

from ...config import get_settings
from .normalize import strip_accents

OTHER_OBJECT = "DALIL ne connaît que les pannes de voiture. Décrivez ce que fait votre voiture (bruit, voyant, fumée, odeur…)."

# Autres appareils et deux-roues ; « un bruit de moto », « comme un frigo » : une comparaison, pas l'objet en panne.
_THINGS = re.compile(
    r"(?<!comme une )(?<!comme un )(?<!comme )(?<!bruit de )(?<!bruit d une )(?<!bruit d un )"
    r"\b(?:telephones?|smartphones?|iphones?|mon portable|ordinateurs?|imprimantes?|frigos?|frigidaires?|refrigerateurs?|"
    r"congelateurs?|machine a (?:laver|cafe|coudre)|lave (?:linge|vaisselle)|seche linge|micro ondes?|televisions?|televiseurs?|"
    r"tele|cuisiniere|chauffe eau|chaudiere|motos?|scooters?|mobylettes?|velos?|trottinettes?|"
    r"robinet de (?:la |ma )?(?:cuisine|salle de bains?|douche)|evier|lavabo|recettes? de|mot de passe|mairie)\b")
_CAR = re.compile(r"\b(?:voitures?|autos?|automobiles?|vehicules?|bagnoles?|moteur|capot|volant|en roulant|je roule|allume cigares?|"
                  r"embrayage|tableau de bord|autoradio|bluetooth|frein(?:s|age)?|habitacle|pare brise|coffre|batterie de la)\b")


def plain(text: str) -> str:
    """Minuscules, sans accents ; apostrophes et tirets remplacés par des espaces."""
    return re.sub(r"\s+", " ", re.sub(r"[’'\-]", " ", strip_accents((text or "").lower()))).strip()


def about_another_object(text: str) -> bool:
    """« Mon téléphone ne charge plus », « ma moto fume » : ce n'est pas une panne de voiture."""
    t = plain(text)
    return bool(_THINGS.search(t)) and not _CAR.search(t)


@lru_cache
def _table() -> dict[str, list[tuple[re.Pattern, float]]]:
    data = json.loads((Path(get_settings().data_dir) / "seed" / "faults.json").read_text(encoding="utf-8"))
    return {f["slug"]: [(re.compile(s), 1.0) if isinstance(s, str) else (re.compile(s[0]), float(s[1])) for s in f["signs"]]
            for f in data["faults"] if f.get("signs")}


def fault_scores(text: str, known: set[str]) -> dict[str, float]:
    """Pannes nommées -> poids du signe le plus net (1 : la pièce est citée ; moins : un signe partagé, comme une odeur)."""
    t = plain(text)
    out = {slug: max((w for p, w in patterns if p.search(t)), default=0.0) for slug, patterns in _table().items() if slug in known}
    return {slug: w for slug, w in out.items() if w > 0}
