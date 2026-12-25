"""Discussions de L'Argus absentes de notre base, retrouvées dans le corpus MQA (25/12/2026).

    DALIL_LARGUS_AUTORISATION="..." python ml/preparer_mqa.py [--telecharger] [--largus-db C:/.../largus_pannes.db]
    -> data/raw/mqa/largus_absents.jsonl                     extrait gardé (avec --telecharger : 1,6 Go lus au fil de l'eau)
    -> data/processed/discussions/a_lire_plus.jsonl, index_plus.jsonl     même forme que ml/preparer_discussions.py

MQA (CLiPS, université d'Anvers, https://huggingface.co/datasets/clips/mqa, CC0) rassemble les questions-réponses balisées
des pages du Common Crawl. Seul le domaine largus.fr est pris : il est couvert par l'accord déclaré avec L'Argus. Les autres
forums français du corpus sont écartés : Caradisiac et L'Internaute refusent l'entraînement de modèles, Auto-Evasion ne
répond plus. La licence CC0 du corpus ne vaut pas accord de ces sites.
Deux réponses au plus par question, sans le rôle de l'auteur : ces discussions sont lues en dernier.
"""
from __future__ import annotations

import argparse
import gzip
import json
import os
import re
import sqlite3
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "data"))
sys.path.insert(0, str(ROOT / "ml"))

from build_training_set import norm, test_texts  # noqa: E402
from pipeline.sources import largus as L, techniconnexion as T  # noqa: E402
from preparer_discussions import OUT, discussion, masquer, sans_citations  # noqa: E402

URL = "https://huggingface.co/datasets/clips/mqa/resolve/main/data/data.fr.cqa.json.gz"
EXTRAIT = ROOT / "data" / "raw" / "mqa" / "largus_absents.jsonl"
DEPART = 2_000_000


def extraire(base: str) -> None:
    with sqlite3.connect(f"file:{base}?mode=ro", uri=True) as c:
        connus = {norm(t or "")[:60] for (t,) in c.execute("select title from topics")}
    EXTRAIT.parent.mkdir(parents=True, exist_ok=True)
    vus, n = set(), 0
    with urllib.request.urlopen(URL) as r, gzip.open(r, "rt", encoding="utf-8") as f, EXTRAIT.open("w", encoding="utf-8") as fo:
        for ligne in f:
            if "largus.fr" not in ligne[-400:]:   # le domaine est écrit en fin de ligne
                continue
            page = json.loads(ligne)
            for q in page["questions"] if page["domain"] == "largus.fr" else []:
                cle = norm((q["name"] or "") + (q["text"] or ""))[:150]
                if norm(q["name"] or "")[:60] in connus or cle in vus or not q["answers"]:
                    continue
                vus.add(cle)
                n += 1
                fo.write(json.dumps({"domain": "largus.fr", "name": q["name"], "text": q["text"], "answers": [
                    {"t": a["text"], "ok": bool(a["is_accepted"])} for a in q["answers"]]}, ensure_ascii=False) + "\n")
    print(n, "discussions extraites")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--telecharger", action="store_true")
    ap.add_argument("--largus-db", default=os.environ.get("DALIL_LARGUS_DB"))
    args = ap.parse_args()
    if not os.environ.get("DALIL_LARGUS_AUTORISATION"):
        raise SystemExit("DALIL_LARGUS_AUTORISATION absent : ces textes ne s'utilisent qu'avec l'accord de L'Argus")
    if args.telecharger or not EXTRAIT.exists():
        extraire(args.largus_db)
    interdits, vus = test_texts(), set()
    for p in (ROOT / "data" / "test_prive").glob("*.jsonl"):
        interdits |= {norm(json.loads(x).get("text", "")) for x in p.read_text(encoding="utf-8").split(chr(10)) if x.strip()}
    lire = lambda p: [json.loads(x) for x in p.read_text(encoding="utf-8").split(chr(10)) if x.strip()]  # noqa: E731
    vus = {norm(r["question"])[:120] for r in lire(OUT / "index.jsonl")}
    debuts = {x[:120] for x in interdits if x}
    n = ecartes = 0
    with (OUT / "a_lire_plus.jsonl").open("w", encoding="utf-8") as fa, (OUT / "index_plus.jsonl").open("w", encoding="utf-8") as fi:
        for r in lire(EXTRAIT):
            titre, corps = r["name"] or "", L.strip_boilerplate(r["text"] or "")
            question = masquer(L.scrub(f"{titre}. {corps}", set()).strip(" ."))
            cle = norm(question)[:120]
            if len(cle) < 25 or cle in vus or cle in debuts or not T.is_diagnostic(titre, corps, False):
                ecartes += 1
                continue
            vus.add(cle)
            suite = sans_citations(question, [("RÉPONSE", masquer(L.scrub(a["t"] or "", set()))) for a in r["answers"]])
            if not suite:
                ecartes += 1
                continue
            fa.write(json.dumps({"n": DEPART + n, "t": discussion("", question, suite)}, ensure_ascii=False) + "\n")
            fi.write(json.dumps({"n": DEPART + n, "id": f"mqa_largus:{n}", "niveau": 2, "controle": False,
                                 "question": re.sub(r"\s+", " ", question)[:2000]}, ensure_ascii=False) + "\n")
            n += 1
    print(f"{n} discussions gardées, {ecartes} écartées (déjà vues, jeux de test, pas une panne)")


if __name__ == "__main__":
    main()
