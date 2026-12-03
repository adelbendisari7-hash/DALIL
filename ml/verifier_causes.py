"""Vérification à la main (une à une) des causes de panne des forums, à plus grande échelle que les règles
d'`extraire_causes_largus.py` : toute discussion où l'auteur dit que c'est réparé et nomme une pièce est candidate ;
chaque cas est lu et tranché (pièce en cause, ou rejet). Rejouable ; aucun texte n'entre dans git.

    python ml/verifier_causes.py tirer --source techniconnexion --n 60 --graine 1      # -> data/processed/lots/...
    python ml/verifier_causes.py afficher data/processed/lots/techniconnexion_g1_000.jsonl
    python ml/verifier_causes.py enregistrer data/processed/lots/techniconnexion_g1_000.jsonl verdicts.json --controle large
    python ml/verifier_causes.py bilan

Verdicts (JSON) : {"<id>": "piece" | "piece|panne" | null}. null = rejeté (hypothèse, plusieurs pièces changées,
pièce hors taxonomie, panne sans panne type…). Une pièce n'est gardée que si elle est la pièce principale (poids 1)
d'une panne type de data/seed/faults.json ; si elle l'est de plusieurs, la panne doit être donnée (« piece|panne »).
Une pièce secondaire d'une panne type (ex. durite-refroidissement|fuite-refroidissement) est acceptée si la panne est donnée.

`--controle large` : les cas vont au grand jeu de contrôle (data/test_prive/<source>_controle_large.jsonl, recréé par
`extraire_causes_largus.py --verifiees`), jamais à l'entraînement. Sans l'option : exemples d'entraînement.
Les identifiants vérifiés (sans texte) et tous les identifiants examinés vont dans data/<source>/causes_verifiees.json.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "data"))
sys.path.insert(0, str(ROOT / "ml"))

from extraire_causes_largus import REUSSITE, SOURCES, TESTS  # noqa: E402
from pipeline.taxonomy_map import categories_fr  # noqa: E402

PROCESSED = ROOT / "data" / "processed"
LOTS = PROCESSED / "lots"


def principal_faults() -> dict[str, list[str]]:
    faults = json.loads((ROOT / "data" / "seed" / "faults.json").read_text(encoding="utf-8"))["faults"]
    out: dict[str, list[str]] = {}
    for f in faults:
        for part, w in (f.get("parts") or {}).items():
            if w >= 1.0:
                out.setdefault(part, []).append(f["slug"])
    return out


def ver_file(source: str) -> Path:
    return ROOT / "data" / SOURCES[source][2] / "causes_verifiees.json"


def load_ver(source: str) -> dict:
    p = ver_file(source)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"causes": [], "examines": []}


def excerpt(solution: str, limit: int = 700) -> str:
    """Phrases de la solution qui nomment une pièce ou disent que c'est réparé."""
    sents = [s.strip() for s in re.split(r"(?<=[.!?\n])\s+", solution or "") if s.strip()]
    keep = [s for s in sents if categories_fr(s) or REUSSITE.search(s)]
    return " / ".join(" ".join(s.split()) for s in keep)[:limit]


ACTION = re.compile(r"chang|rempla|c'?\s?[ée]tai|venai|provenai|\bhs\b|d[ée]fectueu|mort|grill|cass[ée]|neu(f|ve)",
                    re.IGNORECASE)
DOUTE = re.compile(r"\bsemble|\bpense|peut[- ]?[eê]tre|\bsi\b.*\?|\bou\b.*\?|pas encore|"
                   r"toujours (le |la |ce )?(m[eê]me )?(probl|souci|voyant)", re.IGNORECASE)


def score(solution: str) -> int:
    """Plus le score est haut, plus la réponse a l'air d'affirmer une cause réparée (ordre de lecture seulement)."""
    sents = [s for s in re.split(r"(?<=[.!?\n])\s+", solution or "") if s.strip()]
    best = 0
    for i, s in enumerate(sents):
        if categories_fr(s) and ACTION.search(s):
            near = " ".join(sents[i:i + 2])
            best = max(best, 2 + (1 if REUSSITE.search(near) else 0) + (1 if len(categories_fr(s)) == 1 else 0))
    return best - (2 if DOUTE.search(solution or "") else 0)


NOUVELLES = {"fusibles-cosses", "filtre-carburant", "sonde-temperature", "boitier-prechauffage", "volant-moteur"}


def tirer(source: str, n: int, graine: int, nouvelles: bool = False, reexaminer: bool = False,
          pieces: set[str] | None = None) -> Path:
    """`nouvelles` : seulement les discussions dont la solution cite une pièce des pannes types ajoutées le 03/12/2026 ;
    `reexaminer` : y compris celles déjà lues et rejetées (elles l'avaient été faute de panne type)."""
    banned = {json.loads(l)["source_id"] for p in TESTS for l in p.read_text(encoding="utf-8").split(chr(10)) if l.strip()}
    ver = load_ver(source)
    kept = {c["id"] for c in ver["causes"]}
    seen = kept if reexaminer else set(ver.get("examines", [])) | kept
    pool = []
    for line in (PROCESSED / SOURCES[source][0]).read_text(encoding="utf-8").split(chr(10)):
        if not line.strip():
            continue
        r = json.loads(line)
        meta = r.get("meta") or {}
        sol = (meta.get("solution") or "").replace("’", "'")
        if r["id"] in banned or r["id"] in seen or not meta.get("diagnostic", True) or not REUSSITE.search(sol):
            continue
        cands = categories_fr(sol)
        if nouvelles and not NOUVELLES & set(cands):
            continue
        if pieces and not pieces & set(cands):
            continue
        if cands:
            pool.append({"id": r["id"], "question": " ".join(r["text"].split())[:450], "solution": excerpt(sol),
                         "candidats": cands[:5], "score": score(sol)})
    random.Random(graine).shuffle(pool)
    pool.sort(key=lambda x: -x["score"])   # stable : hasard à score égal
    LOTS.mkdir(parents=True, exist_ok=True)
    tag = f"g{graine}" + ("n" if nouvelles else "") + ("p" if pieces else "")
    k = len(list(LOTS.glob(f"{source}_{tag}_*.jsonl")))
    out = LOTS / f"{source}_{tag}_{k:03d}.jsonl"
    out.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in pool[:n]), encoding="utf-8")
    print(f"{min(n, len(pool))} candidats (réserve : {len(pool)}) -> {out}")
    return out


def afficher(lot: Path, de: int = 1, a: int = 10**6) -> None:
    for i, l in enumerate(lot.read_text(encoding="utf-8").split(chr(10)), 1):
        if not l.strip() or not de <= i <= a:
            continue
        r = json.loads(l)
        print(f"#{i} {r['id']} [{', '.join(r['candidats'])}]\n  Q: {r['question']}\n  S: {r['solution']}\n")


def enregistrer(source: str, lot: Path, verdicts: dict, controle: str | None) -> None:
    pf = principal_faults()
    all_parts = {f["slug"]: f.get("parts") or {} for f in
                 json.loads((ROOT / "data" / "seed" / "faults.json").read_text(encoding="utf-8"))["faults"]}
    ids = [json.loads(l)["id"] for l in lot.read_text(encoding="utf-8").split(chr(10)) if l.strip()]
    unknown = set(verdicts) - set(ids)
    if unknown:
        raise SystemExit(f"identifiants absents du lot : {sorted(unknown)[:5]}")
    ver = load_ver(source)
    have = {c["id"] for c in ver["causes"]}
    kept = rejected = 0
    for i in ids:
        v = verdicts.get(i)
        if i not in ver.setdefault("examines", []):
            ver["examines"].append(i)
        if not v or i in have:
            rejected += not v
            continue
        part, _, fault = v.partition("|")
        faults = pf.get(part, [])
        if not fault:
            if len(faults) != 1:
                raise SystemExit(f"{i} : {part} est la pièce principale de {faults or 'aucune panne'} ; donner « piece|panne »")
            fault = faults[0]
        elif fault not in faults and part not in all_parts.get(fault, {}):
            raise SystemExit(f"{i} : {part} n'est pas une pièce de {fault} (pannes : {faults})")
        c = {"id": i, "part": part, "fault": fault}
        if controle:
            c["controle"] = controle
        ver["causes"].append(c)
        kept += 1
    ver_file(source).write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{kept} gardés, {rejected} rejetés ({len(ids)} examinés) -> {ver_file(source)}")


def bilan() -> None:
    for source in SOURCES:
        ver = load_ver(source)
        c = Counter(str(x.get("controle", "entrainement")) for x in ver["causes"])
        print(f"{source} : {dict(c)} ; examinés {len(ver.get('examines', []))}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("tirer")
    t.add_argument("--source", choices=list(SOURCES), required=True)
    t.add_argument("--n", type=int, default=60)
    t.add_argument("--graine", type=int, default=1)
    t.add_argument("--nouvelles", action="store_true", help="pièces des 5 pannes types ajoutées le 03/12/2026")
    t.add_argument("--reexaminer", action="store_true", help="reprendre aussi les discussions déjà lues et rejetées")
    t.add_argument("--pieces", default="", help="pièces voulues, séparées par des virgules (ex. volant-moteur,sonde-temperature)")
    a = sub.add_parser("afficher")
    a.add_argument("lot", type=Path)
    a.add_argument("--de", type=int, default=1)
    a.add_argument("--a", type=int, default=10**6)
    e = sub.add_parser("enregistrer")
    e.add_argument("lot", type=Path)
    e.add_argument("verdicts", type=Path)
    e.add_argument("--controle", choices=["large"], default=None)
    sub.add_parser("bilan")
    args = ap.parse_args()
    if args.cmd == "tirer":
        tirer(args.source, args.n, args.graine, args.nouvelles, args.reexaminer, set(filter(None, args.pieces.split(","))) or None)
    elif args.cmd == "afficher":
        afficher(args.lot, args.de, args.a)
    elif args.cmd == "enregistrer":
        source = next(s for s in SOURCES if args.lot.name.startswith(s))
        enregistrer(source, args.lot, json.loads(args.verdicts.read_text(encoding="utf-8")), args.controle)
    else:
        bilan()


if __name__ == "__main__":
    main()
