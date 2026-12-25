"""Assemble un mélange de classifieurs en un fichier que l'application sait charger (25/12/2026).

    python ml/assembler_melange.py --out ml/artifacts/melange_v5.joblib \\
        ml/artifacts/famille_rerank_a0.25.joblib=0.3 ml/artifacts/eleve/v2=0.35 ml/artifacts/eleve/av2=0.35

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


def assembler(membres: list[tuple[Path, float]], out: Path, piece_de: dict[str, str]) -> str:
    out = out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    total = sum(w for _, w in membres)
    version = "+".join(str(load_classifier(p).version) for p, _ in membres)
    joblib.dump({"kind": "blend", "main_part": piece_de, "version": version,
                 "members": [{"path": os.path.relpath(p.resolve(), out.parent), "weight": round(w / total, 4)}
                             for p, w in membres]}, out)
    return version


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("membres", nargs="+", help="chemin=part")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    membres = [(Path(m.rsplit("=", 1)[0]), float(m.rsplit("=", 1)[1])) for m in args.membres]
    print("écrit :", args.out, "| version :", assembler(membres, Path(args.out), pieces_principales()))


if __name__ == "__main__":
    main()
