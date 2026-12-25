"""Rappels de saison (05/12/2026) : vents de sable, grosses chaleurs, premières pluies, froid.

Le texte vient de `data/seed/saisons.json` (rédigé par l'équipe pour le climat algérien). Chaque rappel part une fois
par an et par client qui a au moins une voiture dans son compte (rappels du jour, `app.notifications`), et il s'affiche
dans « Mon compte » tant que sa période dure.
"""
from __future__ import annotations

import json
from datetime import date
from functools import lru_cache
from pathlib import Path

from ..clock import today_algiers
from ..config import get_settings


@lru_cache
def seasons() -> list[dict]:
    path = Path(get_settings().data_dir) / "seed" / "saisons.json"
    return json.loads(path.read_text(encoding="utf-8"))["seasons"]


def current(today: date | None = None) -> dict | None:
    """Saison dont la période (MM-JJ, bornes comprises) contient ce jour, sinon rien."""
    today = today or today_algiers()
    key = today.strftime("%m-%d")
    for s in seasons():
        if s["from"] <= key <= s["to"]:
            return {k: s[k] for k in ("id", "title", "body", "items")}
    return None
