"""Phrases d'apprentissage à réécrire en darija algérienne et en arabe (02/01/2027).

    python ml/preparer_darija.py [--nombre 24000]  -> data/processed/darija/taches.jsonl, pieces.json (envoyés, privé), index.jsonl (ici)
    kaggle_run.py dataset-darija, carnets 11_darija_*, puis python ml/preparer_eleve_darija.py

Le modèle multilingue garde en arabe une partie de ce qu'il a appris en français ; il lui manque les mots de la darija. On part de
phrases courtes dont la pièce est connue : l'étiquette ne change pas, seule la langue change. Toutes les pièces sont servies : au plus
`PAR_PIECE` phrases chacune, les causes sûres d'abord. Les phrases tirées de `val` ou de `controle` servent de contrôle, jamais d'apprentissage.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "ml")]
OUT = ROOT / "data" / "processed" / "darija"
PAR_PIECE = 420


def choisir(lignes: list[dict], nombre: int, par_piece: int = PAR_PIECE, graine: int = 2) -> list[dict]:
    """Phrases de 3 à 40 mots, réparties entre les pièces ; une seule par discussion."""
    rnd, paquets, vus = random.Random(graine), defaultdict(list), set()
    lignes = [r for r in lignes if r["origine"] in ("court", "resume", "fiche", "verifie") and 3 <= len(r["texte"].split()) <= 40]
    rnd.shuffle(lignes)
    lignes.sort(key=lambda r: -r["poids"])   # les causes sûres d'abord
    for r in lignes:
        piece = max(r["cible"], key=r["cible"].get)
        if r["id"] not in vus and len(paquets[piece]) < par_piece:
            vus.add(r["id"])
            paquets[piece].append(r)
    out = []
    for rang in range(par_piece):   # une phrase de chaque pièce à tour de rôle : un arrêt avant la fin reste équilibré
        tour = [p[rang] for p in paquets.values() if len(p) > rang]
        rnd.shuffle(tour)
        out += tour
    return out[:nombre]


def main() -> None:
    from preparer_expert import lire, pieces, propre
    ap = argparse.ArgumentParser()
    ap.add_argument("--nombre", type=int, default=24000)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    eleve = ROOT / "data" / "processed" / "eleve"
    controle = [{**r, "jeu": "controle"} for r in lire(eleve / "val.jsonl") if r["origine"] == "resume" and len(r["texte"].split()) <= 40]
    choix = controle + [{**r, "jeu": "train"} for r in choisir(lire(eleve / "train.jsonl"), a.nombre)]
    interdits = {r["id"] for r in controle}
    assert not any(r["id"] in interdits for r in choix if r["jeu"] == "train"), "une discussion de contrôle dans l'apprentissage"
    with (OUT / "taches.jsonl").open("w", encoding="utf-8") as f, (OUT / "index.jsonl").open("w", encoding="utf-8") as g:
        for n, r in enumerate(choix):
            f.write(json.dumps({"n": n, "mode": "darija", "t": propre(r["texte"])}, ensure_ascii=False) + "\n")
            g.write(json.dumps({"n": n, **{k: r[k] for k in ("jeu", "id", "texte", "cible", "poids", "origine")}}, ensure_ascii=False) + "\n")
    (OUT / "pieces.json").write_text(json.dumps(pieces(), ensure_ascii=False), encoding="utf-8")
    c = Counter(max(r["cible"], key=r["cible"].get) for r in choix)
    print(len(controle), "de contrôle,", len(choix) - len(controle), "d'apprentissage,", len(c), "pièces ; les plus rares :", c.most_common()[-8:])


if __name__ == "__main__":
    main()
