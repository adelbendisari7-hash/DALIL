"""Compare les classifieurs « texte -> pièce » entre eux et mélangés, sans le reste de la chaîne (25/12/2026).

    python ml/evaluer_eleve.py ACTUEL=ml/artifacts/famille_rerank_a0.25.joblib V2=ml/artifacts/eleve/v2 [...]
        [--melange 0.3,0.5]   mélange du premier avec la moyenne des autres (part laissée au premier)
        [--parmi prive,frais,neuves,dev,demo,ecriture]

Jeux : `prive` = vrais cas des forums mis de côté (data/test_prive/, jamais appris), `dev` = phrases courtes écrites pour les
réglages, `frais` = 51 discussions mises de côté puis vérifiées à la main le 25/12/2026, `demo` = cas de démonstration,
`ecriture` = phrases au style d'Oran (accents absents, abréviations).
Les réglages (part du mélange) se choisissent sur `dev` et sur val ; `prive`, `frais` et `neuves` ne servent qu'à constater.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "ml"))

from assembler_melange import pieces_principales  # noqa: E402
from app.services.diagnosis.classifier import blend, load_classifier, part_proba  # noqa: E402


def jeux(noms: list[str]) -> dict[str, list[tuple[str, set]]]:
    lire = lambda p: [json.loads(x) for x in p.read_text(encoding="utf-8").split(chr(10)) if x.strip()]  # noqa: E731
    out: dict[str, list] = {}
    if "prive" in noms:
        vus = set()
        for nom in ("largus_test", "largus_controle", "largus_controle_large", "techniconnexion_controle", "techniconnexion_controle_large"):
            for r in lire(ROOT / "data" / "test_prive" / f"{nom}.jsonl"):
                if r["source_id"] not in vus:
                    vus.add(r["source_id"])
                    out.setdefault("prive", []).append((r["text"], set(r["expect"])))
    # neuves : 23 discussions mises de côté dont la cause est une des 24 pièces ajoutées le 25/12/2026, relues à la main
    for nom, fichier in (("frais", "controle_frais"), ("neuves", "controle_pieces_neuves")):
        p = ROOT / "data" / "test_prive" / f"{fichier}.jsonl"
        if nom in noms and p.exists():
            out[nom] = [(r["text"], set(r["expect"])) for r in lire(p)]
    for nom, fichier in (("dev", "dev_fr_synthetique"), ("ecriture", "audit_ecriture_oran")):
        if nom in noms:
            out[nom] = [(r["text"], set(r["expect"])) for r in lire(ROOT / "data" / "test" / f"{fichier}.jsonl")
                        if r.get("text") and r.get("expect")]
    if "demo" in noms:
        cas = json.loads((ROOT / "data" / "seed" / "demo_cases.json").read_text(encoding="utf-8"))["cases"]
        out["demo"] = [(c["text"], set(c["expect_parts"])) for c in cas if c.get("expect_parts") and c.get("text")]
    return out


def mesure(rangs: list[tuple[list[str], set]]) -> str:
    n = len(rangs)
    t1, t3 = [r[0] in s for r, s in rangs], [any(p in s for p in r[:3]) for r, s in rangs]
    rnd = random.Random(1)
    tir = sorted(sum(rnd.choices(t1, k=n)) / n for _ in range(400))
    return f"{100 * sum(t1) / n:5.1f} % [{100 * tir[10]:.0f}-{100 * tir[389]:.0f}] / {100 * sum(t3) / n:5.1f} %"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("modeles", nargs="+")
    ap.add_argument("--melange", default="")
    ap.add_argument("--parmi", default="prive,frais,neuves,dev,demo,ecriture")
    args = ap.parse_args()
    piece_de = pieces_principales()
    tests = jeux(args.parmi.split(","))
    sorties: dict[str, dict[str, list[dict]]] = {}
    print("première proposition [intervalle à 95 %] / bonne pièce dans les trois premières")
    for m in args.modeles:
        nom, chemin = m.split("=", 1)
        modele, t0 = load_classifier(Path(chemin)), time.time()
        sorties[nom] = {j: [part_proba(modele, t, piece_de) for t, _ in cas] for j, cas in tests.items()}
        ms = 1000 * (time.time() - t0) / sum(len(c) for c in tests.values())
        afficher(nom, sorties[nom], tests, f"{ms:.0f} ms par texte")
    noms = list(sorties)
    for a in [float(x) for x in args.melange.split(",") if x]:
        reste = (1 - a) / max(1, len(noms) - 1)
        parts = [a] + [reste] * (len(noms) - 1)
        mel = {j: [blend([sorties[n][j][i] for n in noms], parts) for i in range(len(cas))] for j, cas in tests.items()}
        afficher(f"mélange {a:g} {noms[0]}", mel, tests)


def afficher(nom: str, sortie: dict[str, list[dict]], tests: dict, suite: str = "") -> None:
    print(f"{nom:22}", " | ".join(
        f"{j} ({len(tests[j])}) " + mesure([(sorted(p, key=p.get, reverse=True), s) for p, (_, s) in zip(ps, tests[j])])
        for j, ps in sortie.items()), "|", suite, flush=True)


if __name__ == "__main__":
    main()
