"""Apprend ce que vaut chaque réponse aux questions de précision, et mesure ce qu'elles rapportent (29/12/2026).

    python ml/apprendre_questions.py ml/kaggle/_outputs/09_questions_tpu/reponses_qwen38.jsonl [--force 0.7]
    -> ml/artifacts/questions.json   {"questions": [...], "reponses": {question: {pièce: [fréquence de chaque réponse]}}}, hors git

Apprentissage : sur les discussions « train » seulement, fréquence de chaque réponse pour chaque pièce, lissée vers son système
puis vers l'ensemble (une pièce vue 5 fois ne donne pas une certitude). Mesure : sur « val » et « controle », jamais appris ;
DALIL part de son classement, pose la question la plus utile, reçoit la vraie réponse du conducteur quand il l'a écrite dans la
suite de la discussion, sinon « je ne sais pas ». C'est donc un minimum : un client présent répondrait plus souvent.
"""
from __future__ import annotations

import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOSSIER = ROOT / "data" / "processed" / "questions"
LISSAGE = 12.0   # cas fictifs ajoutés à chaque pièce, répartis comme dans son système


def lire(p: Path) -> list[dict]:
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").split("\n") if x.strip()]


def systemes() -> dict[str, str]:
    fam = json.loads((ROOT / "data" / "seed" / "part_categories.json").read_text(encoding="utf-8"))["families"]
    return {c["slug"]: f["slug"] for f in fam for c in f["children"]}


def apprendre(cas: list[dict], banque: list[dict], systeme: dict[str, str], lissage: float = LISSAGE) -> dict:
    """cas = [{"piece", "reponses": {question: rang}}] -> {question: {pièce: [fréquences]}}"""
    out = {}
    for q in banque:
        k = len(q["options"])
        par_piece, par_syst, tout = defaultdict(Counter), defaultdict(Counter), Counter()
        for c in cas:
            o = c["reponses"].get(q["id"])
            if o is not None:
                par_piece[c["piece"]][o] += 1
                par_syst[systeme.get(c["piece"])][o] += 1
                tout[o] += 1
        n = sum(tout.values())
        ens = [(tout[i] + 1) / (n + k) for i in range(k)]
        syst = {s: [(x[i] + lissage * ens[i]) / (sum(x.values()) + lissage) for i in range(k)] for s, x in par_syst.items()}
        out[q["id"]] = {p: [round((par_piece[p][i] + lissage * syst.get(s, ens)[i]) / (sum(par_piece[p].values()) + lissage), 4)
                            for i in range(k)] for p, s in systeme.items()}
    return out


def maj(p: dict[str, float], freq: dict[str, list[float]], rang: int, force: float) -> dict[str, float]:
    """Reclasse les pièces après une réponse (règle de Bayes, adoucie par `force`)."""
    q = {x: v * freq[x][rang] ** force if x in freq else v for x, v in p.items()}
    s = sum(q.values()) or 1.0
    return {x: v / s for x, v in q.items()}


def utilite(p: dict[str, float], freq: dict[str, list[float]], force: float) -> float:
    """Baisse moyenne de l'incertitude (entropie) si l'on pose cette question."""
    connues = {x: v for x, v in p.items() if x in freq}
    total = sum(connues.values())
    if not total:
        return 0.0
    h = lambda d: -sum(v * math.log(v) for v in d.values() if v > 0)  # noqa: E731
    k, apres = len(next(iter(freq.values()))), 0.0
    for o in range(k):
        po = sum(v * freq[x][o] for x, v in connues.items()) / total
        if po > 0:
            apres += po * h(maj(connues, freq, o, force))
    return h({x: v / total for x, v in connues.items()}) - apres


def choisir(p: dict[str, float], table: dict, deja: set[str], force: float, repond: dict[str, float] | None = None) -> str | None:
    """Question la plus utile ; `repond` = part des conducteurs capables d'y répondre."""
    notes = {q: utilite(p, f, force) * (repond or {}).get(q, 1.0) for q, f in table.items() if q not in deja}
    return max(notes, key=notes.get) if notes and max(notes.values()) > 0 else None


def haut(p: dict[str, float], k: int) -> list[str]:
    return sorted(p, key=p.get, reverse=True)[:k]


def charger(reponses: Path) -> tuple[list[dict], list[dict], Counter]:
    banque = json.loads((DOSSIER / "banque.json").read_text(encoding="utf-8"))
    index, cas, bilan = {r["n"]: r for r in lire(DOSSIER / "index_q.jsonl")}, [], Counter()
    for r in lire(reponses):
        if "illisible" in r:
            bilan["illisible"] += 1
            continue
        cas.append({**index[r["n"]], "debut": r["debut"], "suite_rep": r["suite"], "reponses": {**r["suite"], **r["debut"]}})
        bilan[cas[-1]["jeu"]] += 1
    return banque, cas, bilan


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("reponses", type=Path)
    ap.add_argument("--out", type=Path, default=ROOT / "ml" / "artifacts" / "questions.json")
    a = ap.parse_args()
    banque, cas, bilan = charger(a.reponses)
    train = [c for c in cas if c["jeu"] == "train"]
    table = apprendre(train, banque, systemes())
    vues = Counter(q for c in train for q in c["reponses"])
    a.out.write_text(json.dumps({"questions": banque, "reponses": table, "vues": vues}, ensure_ascii=False), encoding="utf-8")
    print(dict(bilan), "|", a.out)
    for q in banque:
        print(f"{vues[q['id']]:6} {q['id']:20} {q['text']}")


if __name__ == "__main__":
    main()
