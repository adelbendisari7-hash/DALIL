"""Juge l'« expert » (carnet 10_expert_tpu) face au mélange en service, sur les mêmes questions jamais apprises (01/01/2027).

    python ml/evaluer_expert.py [dossier des sorties]     par défaut ml/kaggle/_outputs/10_expert_tpu

Pour chaque condition (voir preparer_expert.py) : bonne pièce en 1re place, dans les 3 et les 5 premières, pour l'expert, pour DALIL
sur les mêmes questions, et pour leur mélange. Le poids du mélange se choisit sur `val` et se constate sur `controle`.
« hasard » : intervalle à 95 % de l'écart entre expert et DALIL en 1re place (tirages avec remise des questions).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ml"))
from preparer_expert import OUT, analyses, lire  # noqa: E402

MODES = ("seul", "cas", "analyse_cas", "reflexion", "tout_reflexion", "titre", "titre_cas")
POIDS = (0.0, 0.15, 0.3, 0.45, 0.6, 0.8, 1.0)


def normer(liste: list) -> dict[str, float]:
    """Les probabilités de l'expert (0 à 100, pas toujours de somme 100) ramenées à une somme de 1 ; à égalité, l'ordre donné départage."""
    d = {c: max(float(p), 0.01) - 1e-4 * i for i, (c, p) in enumerate(liste)}
    s = sum(d.values())
    return {c: p / s for c, p in d.items()}


def meler(a: dict, b: dict, part: float) -> dict:
    return {c: part * a.get(c, 0.0) + (1 - part) * b.get(c, 0.0) for c in a.keys() | b.keys()}


def rang(p: dict, piece: str) -> int:
    return 1 + sum(1 for c, v in p.items() if c not in (piece, "autre") and v > p.get(piece, 0.0)) if p.get(piece) else 99


def notes(rangs: list[int]) -> str:
    r = np.array(rangs)
    return " / ".join(f"{100 * (r <= k).mean():4.1f}" for k in (1, 3, 5))


def ecart(a: list[int], b: list[int]) -> str:
    d = (np.array(a) <= 1).astype(float) - (np.array(b) <= 1)
    t = np.random.default_rng(1).choice(d, (4000, len(d))).mean(1)
    return f"{100 * d.mean():+.1f} [{100 * np.quantile(t, .025):+.1f} ; {100 * np.quantile(t, .975):+.1f}]"


def main() -> None:
    dossier = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "ml" / "kaggle" / "_outputs" / "10_expert_tpu"
    index = {r["n"]: r for r in lire(OUT / "index.jsonl") if r["jeu"] != "darija"}
    titres = {r["n"]: r["titre"] for r in lire(OUT / "titres.jsonl")}
    messages = {r["n"]: r["t"].split("PREMIER MESSAGE : ", 1)[1].split("\nSUITE :")[0].strip()
                for r in lire(OUT.parent / "questions" / "a_lire_q.jsonl") if r["n"] in index}
    dalil = analyses([*messages.values(), *titres.values()])
    for mode in MODES:
        f = next((x for m in ("qwen38", "gemma4") if (x := dossier / f"expert_{m}_{mode}.jsonl").exists()), dossier / "absent")
        if not f.exists():
            print(f"{mode} : absent")
            continue
        rep = {int(r["n"]): r for r in lire(f)}
        bons = {n: normer(r["pieces"]) for n, r in rep.items() if r.get("pieces")}
        print(f"\n{mode} : {len(rep)} réponses, {len(rep) - len(bons)} illisibles")
        lu = titres if mode.startswith("titre") else messages
        for jeu in ("val", "controle"):
            ns = [n for n in bons if index[n]["jeu"] == jeu and n in lu]
            if not ns:
                continue
            p = [index[n]["piece"] for n in ns]
            rangs = {w: [rang(meler(bons[n], dalil[lu[n]], w), x) for n, x in zip(ns, p)] for w in POIDS}
            if jeu == "val":
                choix = max(POIDS, key=lambda w: sum((np.array(rangs[w]) <= k).mean() for k in (1, 3)))
            print(f"  {jeu:9}{len(ns):4}  expert {notes(rangs[1.0])}   DALIL {notes(rangs[0.0])}   mélange {choix:.2f} : {notes(rangs[choix])}"
                  f"   expert-DALIL {ecart(rangs[1.0], rangs[0.0])}   mélange-DALIL {ecart(rangs[choix], rangs[0.0])}")


if __name__ == "__main__":
    main()
