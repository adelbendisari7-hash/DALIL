"""Bruit du moteur enregistré sur l'accueil : une information à part entière du diagnostic (04/12/2026).

Le modèle des sons (services/engine_sound_model.py) dit à quoi ressemble le bruit (cliquetis, ratés, courroie…) avec
une probabilité. L'interface renvoie ces bruits avec la demande de diagnostic ; pour chacun, la table
`data/seed/engine_sounds.json` donne, comme pour les voyants (lights.py) :
- la phrase française ajoutée au texte lu par la recherche et le classifieur ;
- les pannes types qu'il désigne, avec leur poids, multiplié ici par la probabilité du bruit.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from ...config import get_settings

MIN_P = 0.15      # un bruit jugé moins probable que cela n'est pas pris en compte
MAX_SOUNDS = 2


@dataclass(frozen=True)
class HeardSound:
    type: str
    p: float


@lru_cache
def sound_table() -> dict[str, dict]:
    path = Path(get_settings().data_dir) / "seed" / "engine_sounds.json"
    return json.loads(path.read_text(encoding="utf-8"))["sounds"]


def parse(raw: list[dict] | None) -> list[HeardSound]:
    """Bruits reçus -> bruits connus, sans doublon, les plus probables d'abord (un type inconnu est ignoré)."""
    table, seen, out = sound_table(), set(), []
    for item in sorted(raw or [], key=lambda x: -float(x.get("p", 0) or 0)):
        kind, p = str(item.get("type", "")), min(1.0, max(0.0, float(item.get("p", 0) or 0)))
        if kind in table and kind not in seen and p >= MIN_P:
            seen.add(kind)
            out.append(HeardSound(kind, round(p, 2)))
    return out[:MAX_SOUNDS]


def phrases(sounds: list[HeardSound]) -> list[str]:
    table = sound_table()
    return [table[s.type]["phrase"] for s in sounds]


def fault_scores(sounds: list[HeardSound], known: set[str]) -> dict[str, float]:
    table, scores = sound_table(), {}
    for s in sounds:
        for slug, w in table[s.type].get("faults", {}).items():
            if slug in known:
                scores[slug] = max(scores.get(slug, 0.0), float(w) * s.p)
    return scores


def for_diagnosis(types: list[dict]) -> list[dict]:
    """Avis du modèle (trois types les plus probables) -> bruits à joindre au diagnostic."""
    return [{"type": s.type, "p": s.p} for s in parse(types)]
