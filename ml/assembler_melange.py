"""Assemble un mélange de classifieurs en un fichier que l'application sait charger (25/12/2026).

    python ml/assembler_melange.py --out ml/artifacts/melange_v6b.joblib --court 0.4,8,30 --court-darija 1.0,8,30 --version v6b-phrases-courtes-20270101 \\
        ml/artifacts/famille_rerank_a0.25.joblib=0.05 ml/artifacts/eleve/v6_v2=0.475 ml/artifacts/eleve/v6_av2=0.475

--court part,mots,mots : part du premier membre pour un texte court (jusqu'à 8 mots ici), qui rejoint sa part normale à 30
mots. Le premier membre doit alors être l'ancien modèle. --court-darija : la même chose pour un texte venu de la darija ou
de l'arabe, où l'ancien modèle décide seul. Régler --court sur de vrais titres de discussions, pas sur des phrases écrites
pour les tests (erreur de la version 6, corrigée le 01/01/2027).

Le fichier garde les chemins des membres relatifs à lui-même : déplacer l'ensemble. Les parts se choisissent avec
ml/evaluer_eleve.py. Pour revenir en arrière : remettre l'ancien fichier dans DALIL_CLASSIFIER_PATH.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import joblib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.diagnosis.classifier import load_classifier  # noqa: E402


def pieces_principales() -> dict[str, str]:
    pannes = json.loads((ROOT / "data" / "seed" / "faults.json").read_text(encoding="utf-8"))["faults"]
    return {f["slug"]: max(f["parts"].items(), key=lambda x: x[1])[0] for f in pannes}


def assembler(membres: list[tuple[Path, float]], out: Path, piece_de: dict[str, str],
              court: tuple[float, int, int] | None = None, panne_de: dict[str, str] | None = None,
              version: str | None = None, court_darija: tuple[float, int, int] | None = None) -> str:
    out = out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    total = sum(w for _, w in membres)
    version = version or "+".join(str(load_classifier(p).version) for p, _ in membres)
    joblib.dump({"kind": "blend", "main_part": piece_de, "version": version, "short": court,
                 "short_dialect": court_darija,
                 "part_fault": panne_de,
                 # barres obliques : le fichier fabriqué sous Windows doit se charger sur un serveur Linux
                 "members": [{"path": Path(os.path.relpath(p.resolve(), out.parent)).as_posix(), "weight": round(w / total, 4)}
                             for p, w in membres]}, out)
    return version


def pannes_des_pieces() -> dict[str, str]:
    """Pièce -> sa panne : celle dont elle est la pièce principale, sinon celle où elle pèse le plus."""
    faults = json.loads((ROOT / "data" / "seed" / "faults.json").read_text(encoding="utf-8"))["faults"]
    best: dict[str, tuple] = {}
    for f in faults:
        haut = max(f["parts"].values())
        for part, w in f["parts"].items():
            best[part] = max(best.get(part, (-1.0, "")), (w / haut, f["slug"]))
    return {part: slug for part, (_, slug) in best.items()}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("membres", nargs="+", help="chemin=part")
    ap.add_argument("--out", required=True)
    ap.add_argument("--court", help="part,mots,mots")
    ap.add_argument("--court-darija", help="la même chose pour un texte venu de la darija ou de l'arabe")
    ap.add_argument("--version")
    args = ap.parse_args()
    membres = [(Path(m.rsplit("=", 1)[0]), float(m.rsplit("=", 1)[1])) for m in args.membres]
    regle = lambda s: (lambda a, b, c: (float(a), int(b), int(c)))(*s.split(",")) if s else None  # noqa: E731
    print("écrit :", args.out, "| version :",
          assembler(membres, Path(args.out), pieces_principales(), regle(args.court),
                    pannes_des_pieces(), args.version, regle(args.court_darija)))


if __name__ == "__main__":
    main()
