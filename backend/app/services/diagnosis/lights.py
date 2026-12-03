"""Voyants du tableau de bord touchés sur l'accueil : une information à part entière du diagnostic (03/12/2026).

Avant, toucher un voyant ajoutait seulement une phrase au texte. Désormais l'interface envoie la liste des voyants
(identifiant + « fixe » ou « clignote ») ; pour chacun, la table `data/seed/warning_lights.json` donne :
- la phrase française ajoutée au texte lu par la recherche et le classifieur (comme avant) ;
- les pannes types qu'il désigne, avec leur poids : une composante du classement, au même titre que les codes OBD,
  qui tient même si l'utilisateur efface la phrase ou écrit dans une autre langue ;
- le message de sûreté éventuel (huile, température, frein, moteur qui clignote) : le diagnostic dit de ne pas rouler.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from ...config import get_settings

STATES = ("fixe", "clignote")


@dataclass(frozen=True)
class LitLight:
    id: str
    state: str = "fixe"


@lru_cache
def light_table() -> dict[str, dict]:
    path = Path(get_settings().data_dir) / "seed" / "warning_lights.json"
    return json.loads(path.read_text(encoding="utf-8"))["lights"]


def _pick(entry: dict, key: str, state: str):
    """Valeur propre au voyant qui clignote si la table en donne une, sinon la valeur du voyant fixe."""
    return entry.get(f"{key}_clignote", entry.get(key)) if state == "clignote" else entry.get(key)


def parse(raw: list[dict] | None) -> list[LitLight]:
    """Voyants reçus -> voyants connus, sans doublon (un identifiant inconnu est ignoré)."""
    table, seen, out = light_table(), set(), []
    for item in raw or []:
        lid, state = str(item.get("id", "")), str(item.get("state", "fixe"))
        if lid in table and lid not in seen:
            seen.add(lid)
            out.append(LitLight(lid, state if state in STATES else "fixe"))
    return out


def phrases(lights: list[LitLight]) -> list[str]:
    table = light_table()
    return [_pick(table[x.id], "phrase", x.state) for x in lights]


def fault_scores(lights: list[LitLight], known: set[str]) -> dict[str, float]:
    """Poids de chaque panne type : le plus fort que lui donne l'un des voyants allumés."""
    table, scores = light_table(), {}
    for x in lights:
        for slug, w in (_pick(table[x.id], "faults", x.state) or {}).items():
            if slug in known:
                scores[slug] = max(scores.get(slug, 0.0), float(w))
    return scores


def stop_messages(lights: list[LitLight]) -> list[str]:
    table = light_table()
    return [m for x in lights if (m := _pick(table[x.id], "stop", x.state))]
