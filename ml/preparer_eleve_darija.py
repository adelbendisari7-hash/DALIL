"""Jeu d'entraînement français + darija + arabe pour un élève multilingue (02/01/2027).

    python ml/preparer_eleve_darija.py   lit data/processed/darija/index.jsonl et ml/kaggle/_outputs/11_darija_*/expert_gemma4_darija.jsonl
    -> data/processed/eleve_darija/{train,val}.jsonl ; puis kaggle_run.py dataset-eleve-darija et carnet 08_eleve_darija

Chaque phrase réécrite garde l'étiquette de sa phrase française. Trois écritures : darija en lettres arabes (`dz_arabe`), en lettres
latines (`dz_latin`), arabe standard (`ar_standard`). Les phrases tirées de la validation vont dans `val.jsonl`, jamais dans `train.jsonl`.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "ml")]
OUT = ROOT / "data" / "processed" / "eleve_darija"
FORMES = {"arabe": "dz_arabe", "latin": "dz_latin", "standard": "ar_standard"}
ARABE = re.compile(r"[؀-ۿ]")
PART = 0.8   # une réécriture compte un peu moins que la phrase d'origine : le grand modèle se trompe parfois de mot


def retenir(forme: str, texte: str, source: str) -> str | None:
    """La réécriture nettoyée, ou None : vide, coupée, recopiée du français, ou dans la mauvaise écriture."""
    t = re.sub(r"\s+", " ", texte).strip()
    if len(t) < 6 or len(t) >= 598 or t.lower() == re.sub(r"\s+", " ", source).strip().lower():
        return None
    lettres = [c for c in t if c.isalpha()]
    part = sum(bool(ARABE.match(c)) for c in lettres) / max(1, len(lettres))
    if (forme == "latin" and part > 0.05) or (forme != "latin" and part < 0.5):
        return None
    return t


def lignes(index: dict[int, dict], reponses: list[dict]) -> tuple[list[dict], Counter]:
    out, bilan, vus = [], Counter(), set()
    for rep in reponses:
        r = index[int(rep["n"])]
        for forme, origine in FORMES.items():
            t = retenir(forme, rep.get(forme) or "", r["texte"])
            if t is None or t in vus:
                bilan[f"{origine} écartée"] += 1
                continue
            vus.add(t)
            bilan[origine] += 1
            out.append({"texte": t, "cible": r["cible"], "poids": round(r["poids"] * PART, 4), "origine": origine, "id": r["id"], "jeu": r["jeu"]})
    return out, bilan


def main() -> None:
    from preparer_expert import lire
    index = {r["n"]: r for r in lire(ROOT / "data" / "processed" / "darija" / "index.jsonl")}
    reponses = [r for p in sorted((ROOT / "ml" / "kaggle" / "_outputs").glob("11_darija_*/expert_gemma4_darija.jsonl")) for r in lire(p)]
    dz, bilan = lignes(index, reponses)
    eleve = ROOT / "data" / "processed" / "eleve"
    train, val = lire(eleve / "train.jsonl"), lire(eleve / "val.jsonl")
    interdits = {r["id"] for r in val}
    train_dz = [r for r in dz if r["jeu"] == "train"]
    assert not any(r["id"] in interdits for r in train_dz), "une discussion de validation dans l'apprentissage"
    OUT.mkdir(parents=True, exist_ok=True)
    for nom, lot in (("train", train + train_dz), ("val", val + [r for r in dz if r["jeu"] != "train"])):
        with (OUT / f"{nom}.jsonl").open("w", encoding="utf-8") as f:
            for r in lot:
                f.write(json.dumps({k: v for k, v in r.items() if k != "jeu"}, ensure_ascii=False) + "\n")
        print(nom, len(lot), Counter(r["origine"] for r in lot))
    print(len(reponses), "réponses ;", dict(bilan))


if __name__ == "__main__":
    main()
