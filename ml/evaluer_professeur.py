"""Mesure le professeur sur les cas déjà vérifiés à la main (niveau 0 de ml/preparer_discussions.py).

    python ml/evaluer_professeur.py ml/kaggle/_outputs/07_professeur_essai_qwen4/etiquettes_qwen4_preuve.jsonl [autre.jsonl ...]
        [--desaccords 20] [--rares]

Justesse = part des réponses « confirmee » dont la pièce est celle du corrigé ; couverture = part des cas du corrigé que
le professeur dit confirmés. Avec deux fichiers ou plus, montre aussi la justesse quand les modèles sont d'accord.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOSSIER = ROOT / "data" / "processed" / "discussions"


def charger(p) -> dict[int, dict]:
    out = {}
    for line in Path(p).read_text(encoding="utf-8").split(chr(10)):
        if line.strip():
            r = json.loads(line)
            out[r["n"]] = r
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("fichiers", nargs="+")
    ap.add_argument("--desaccords", type=int, default=0)
    args = ap.parse_args()
    index = charger(DOSSIER / "index.jsonl")
    juges = {Path(f).stem.replace("etiquettes_", ""): charger(f) for f in args.fichiers}
    for nom, rep in juges.items():
        cas = [n for n in rep if index[n]["corrige"]]
        conf = [n for n in cas if rep[n]["etat"] == "confirmee"]
        juste = [n for n in conf if rep[n]["piece"] == index[n]["corrige"]]
        tous = [n for n in cas if rep[n].get("piece") == index[n]["corrige"]]
        print(f"{nom} : {len(rep)} lues, {len(cas)} avec corrigé | confirmées {len(conf)}, justes {len(juste)} "
              f"({100 * len(juste) / max(1, len(conf)):.1f} %) | bonne pièce, tous états : {100 * len(tous) / max(1, len(cas)):.1f} % "
              f"| états {dict(Counter(r['etat'] for r in rep.values()))}")
    if len(juges) > 1:
        noms = list(juges)
        a, b = juges[noms[0]], juges[noms[1]]
        cas = [n for n in a if n in b and index[n]["corrige"]]
        acc = [n for n in cas if a[n]["etat"] == b[n]["etat"] == "confirmee" and a[n]["piece"] == b[n]["piece"]]
        ok = sum(a[n]["piece"] == index[n]["corrige"] for n in acc)
        print(f"accord {noms[0]} / {noms[1]} : {len(acc)} cas sur {len(cas)}, justes {ok} ({100 * ok / max(1, len(acc)):.1f} %)")
    if args.desaccords:
        textes = charger(DOSSIER / "a_lire.jsonl")
        nom, rep = next(iter(juges.items()))
        faux = [n for n in rep if index[n]["corrige"] and rep[n].get("piece") != index[n]["corrige"]][:args.desaccords]
        for n in faux:
            print(f"\n--- {n} corrigé={index[n]['corrige']} | " + " | ".join(
                f"{k}: {v[n]['etat']}/{v[n]['piece']}/{v[n].get('autre')}" for k, v in juges.items() if n in v))
            print("preuve :", rep[n].get("preuve"))
            t = textes[n]["t"]
            print(t[:350].replace("\n", " "), "[…]", t[-450:].replace("\n", " ") if len(t) > 800 else "")


if __name__ == "__main__":
    main()
