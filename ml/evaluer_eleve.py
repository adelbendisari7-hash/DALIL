"""Compare les classifieurs « texte -> pièce » entre eux et mélangés, sans le reste de la chaîne (25/12/2026).

    python ml/evaluer_eleve.py ACTUEL=ml/artifacts/famille_rerank_a0.25.joblib V2=ml/artifacts/eleve/v2 [...]
        [--melange 0.3,0.5]   mélange du premier avec la moyenne des autres (part laissée au premier)
        [--parmi prive,dev,demo,ecriture]

Jeux : `prive` = vrais cas des forums mis de côté (data/test_prive/, jamais appris), `dev` = phrases courtes écrites pour les
réglages, `demo` = cas de démonstration, `ecriture` = phrases au style d'Oran (accents absents, abréviations).
Les réglages (part du mélange) se choisissent sur `dev` et sur val ; `prive` ne sert qu'à constater.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.diagnosis.classifier import load_classifier  # noqa: E402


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
    for nom, fichier in (("dev", "dev_fr_synthetique"), ("ecriture", "audit_ecriture_oran")):
        if nom in noms:
            out[nom] = [(r["text"], set(r["expect"])) for r in lire(ROOT / "data" / "test" / f"{fichier}.jsonl")
                        if r.get("text") and r.get("expect")]
    if "demo" in noms:
        cas = json.loads((ROOT / "data" / "seed" / "demo_cases.json").read_text(encoding="utf-8"))["cases"]
        out["demo"] = [(c["text"], set(c["expect_parts"])) for c in cas if c.get("expect_parts") and c.get("text")]
    return out


def en_pieces(modele, probs: dict[str, float], piece_de: dict[str, str]) -> dict[str, float]:
    if getattr(modele, "target", "fault") == "part":
        out = dict(probs)
    else:
        out = defaultdict(float)
        for panne, p in probs.items():
            if panne in piece_de:
                out[piece_de[panne]] += p
    out.pop("autre", None)
    total = sum(out.values()) or 1.0
    return {k: v / total for k, v in out.items()}


def melanger(listes: list[dict], parts: list[float]) -> dict[str, float]:
    """Moyenne géométrique : une pièce doit plaire un peu à tous les modèles."""
    cles = {k for d in listes for k in d}
    s = {k: math.exp(sum(w * math.log(d.get(k, 0.0) + 1e-4) for d, w in zip(listes, parts))) for k in cles}
    total = sum(s.values())
    return {k: v / total for k, v in s.items()}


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
    ap.add_argument("--parmi", default="prive,dev,demo,ecriture")
    args = ap.parse_args()
    pannes = json.loads((ROOT / "data" / "seed" / "faults.json").read_text(encoding="utf-8"))["faults"]
    piece_de = {f["slug"]: max(f["parts"].items(), key=lambda x: x[1])[0] for f in pannes}
    tests = jeux(args.parmi.split(","))
    sorties: dict[str, dict[str, list[dict]]] = {}
    print("première proposition [intervalle à 95 %] / bonne pièce dans les trois premières")
    for m in args.modeles:
        nom, chemin = m.split("=", 1)
        modele, t0 = load_classifier(Path(chemin)), time.time()
        sorties[nom] = {j: [en_pieces(modele, modele.predict_proba(t), piece_de) for t, _ in cas] for j, cas in tests.items()}
        ms = 1000 * (time.time() - t0) / sum(len(c) for c in tests.values())
        afficher(nom, sorties[nom], tests, f"{ms:.0f} ms par texte")
    noms = list(sorties)
    for a in [float(x) for x in args.melange.split(",") if x]:
        reste = (1 - a) / max(1, len(noms) - 1)
        parts = [a] + [reste] * (len(noms) - 1)
        mel = {j: [melanger([sorties[n][j][i] for n in noms], parts) for i in range(len(cas))] for j, cas in tests.items()}
        afficher(f"mélange {a:g} {noms[0]}", mel, tests)


def afficher(nom: str, sortie: dict[str, list[dict]], tests: dict, suite: str = "") -> None:
    print(f"{nom:22}", " | ".join(
        f"{j} ({len(tests[j])}) " + mesure([(sorted(p, key=p.get, reverse=True), s) for p, (_, s) in zip(ps, tests[j])])
        for j, ps in sortie.items()), "|", suite, flush=True)


if __name__ == "__main__":
    main()
