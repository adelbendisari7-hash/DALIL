"""Jeu d'entraînement de l'« élève » : le petit modèle français qui trouve la pièce depuis la question seule (25/12/2026).

    python ml/preparer_eleve.py ml/kaggle/_outputs/07_professeur_a/etiquettes_gemma4_a.jsonl [autres fichiers ...]
    -> data/processed/eleve/train.jsonl, val.jsonl   {"texte", "cible": {pièce: part}, "poids", "origine", "id"}
    -> data/processed/eleve/corpus.txt.gz            discussions françaises à lire librement (sans les cas de contrôle)
    -> data/processed/eleve/bilan.json               ce qui a été gardé et écarté

Chaque discussion lue par le professeur donne jusqu'à deux textes : la question du forum telle quelle, et les symptômes
résumés en une ou deux phrases (longueur habituelle des questions posées à DALIL). La réponse à apprendre est souple : la
pièce trouvée, plus une petite part pour les autres pièces à vérifier.

Garde-fous : les discussions « controle » et les jeux de test (data/test_prive/, data/test/) ne sont jamais prises ; un
résumé qui nomme la pièce trouvée est écarté ; les résumés de cas anglais comptent moins et ne servent jamais à mesurer.
Sortie hors git (textes de forums).
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "data"))
sys.path.insert(0, str(ROOT / "ml"))
sys.path.insert(0, str(ROOT / "backend"))

from build_training_set import norm, test_texts  # noqa: E402
from pipeline.taxonomy_map import categories_fr, taxonomy  # noqa: E402

DISCUSSIONS = ROOT / "data" / "processed" / "discussions"
OUT = ROOT / "data" / "processed" / "eleve"
VERIFIES = ROOT / "data" / "processed" / "forums_causes_verifiees_v4.jsonl"
EXEMPLES = ROOT / "data" / "seed" / "diagnosis_examples_fr.jsonl"
POIDS = {"verifie": 2.0, "confirmee": 1.0, "probable": 0.35, "resume": 0.7, "resume_en": 0.5, "fiche": 1.0}
PART_AUTRES = 0.15       # part de la réponse laissée aux autres pièces à vérifier
VAL_POUR_MILLE = 50


def lire(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").split(chr(10)) if x.strip()]


def hache(s: str) -> int:
    return int(hashlib.sha1(s.encode()).hexdigest(), 16)


def cible(piece: str, possibles: list[str]) -> dict[str, float]:
    autres = [p for p in possibles if p != piece][:3]
    if not autres:
        return {piece: 1.0}
    poids = [3, 2, 1][:len(autres)]
    out = {p: round(PART_AUTRES * w / sum(poids), 4) for p, w in zip(autres, poids)}
    return {piece: 1.0 - sum(out.values()), **out}


def fusionner(avis: list[dict]) -> dict | None:
    """Un avis par professeur. Accord : on garde, un peu plus fort ; désaccord sur une panne confirmée : réponse partagée."""
    avis = [a for a in avis if a.get("etat") in ("confirmee", "probable") and a.get("piece") not in (None, "aucune")]
    if not avis:
        return None
    pieces = Counter(a["piece"] for a in avis)
    conf = [a for a in avis if a["etat"] == "confirmee"]
    premier = (conf or avis)[0]
    if len(pieces) == 1:
        poids = POIDS["confirmee" if conf else "probable"] * (1.25 if len(avis) > 1 else 1.0)
        return {**premier, "cible": cible(premier["piece"], premier.get("possibles", [])), "poids": poids, "accord": True}
    if conf and len({a["piece"] for a in conf}) == 1:   # un seul professeur a vu une confirmation
        return {**premier, "cible": cible(premier["piece"], [a["piece"] for a in avis if a not in conf]),
                "poids": POIDS["confirmee"] * 0.6, "accord": False}
    part = {p: round(n / len(avis), 4) for p, n in pieces.items()}
    return {**premier, "cible": part, "poids": POIDS["probable"] * 0.6, "accord": False}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("etiquettes", nargs="+")
    args = ap.parse_args()
    index = {r["n"]: r for nom in ("index.jsonl", "index_en.jsonl", "index_plus.jsonl")
             if (DISCUSSIONS / nom).exists() for r in lire(DISCUSSIONS / nom)}
    avis = defaultdict(list)
    for f in args.etiquettes:
        for r in lire(Path(f)):
            avis[r["n"]].append(r)
    pieces = set(taxonomy()["parent"])
    interdits = test_texts()
    for p in (ROOT / "data" / "test_prive").glob("*.jsonl"):
        interdits |= {norm(r.get("text", "")) for r in lire(p)}
    lignes, bilan, vus = [], Counter(), set()

    def ajouter(texte, c, poids, origine, rid, val=False):
        cle = norm(texte)
        if len(cle) < 12 or cle in interdits or cle in vus:
            bilan["écarté : texte vide, déjà vu ou dans un jeu de test"] += 1
            return
        vus.add(cle)
        lignes.append({"texte": texte, "cible": c, "poids": round(poids, 3), "origine": origine, "id": rid, "val": val})

    verifies = {r["id"] for r in index.values() if r.get("corrige")}
    for r in lire(VERIFIES):
        ajouter(r["text"], {r["part"]: 1.0}, POIDS["verifie"], "verifie", r["id"], False)
    for n, lot in avis.items():
        r = index[n]
        if r.get("controle"):
            bilan["écarté : mis de côté pour le contrôle"] += 1
            continue
        f = fusionner(lot)
        if not f:
            bilan["écarté : pas de panne trouvée"] += 1
            continue
        francais = not 1_000_000 <= n < 2_000_000   # voir DEPART dans ml/preparer_anglais.py et ml/preparer_mqa.py
        if r.get("corrige"):   # la main l'emporte sur le professeur, qui ne sert plus qu'au résumé
            f = {**f, "cible": {r["corrige"]: 1.0}, "piece": r["corrige"], "poids": 1.0} if f["piece"] == r["corrige"] else None
            if not f:
                continue
        val = francais and f["etat"] == "confirmee" and r["id"] not in verifies and hache("val" + r["id"]) % 1000 < VAL_POUR_MILLE
        if francais and not r.get("corrige"):
            ajouter(r["question"], f["cible"], f["poids"], f["etat"], r["id"], val)
        resume = (f.get("symptomes") or "").strip()
        if resume and f["piece"] in categories_fr(resume):
            bilan["résumé écarté : nomme la pièce"] += 1
        elif resume:
            poids = f["poids"] * POIDS["resume" if francais else "resume_en"]
            ajouter(resume, f["cible"], poids, "resume" if francais else "resume_en", r["id"], val)
    f2p = {f["slug"]: max(f["parts"].items(), key=lambda x: x[1])[0]
           for f in json.loads((ROOT / "data" / "seed" / "faults.json").read_text(encoding="utf-8"))["faults"]}
    for r in lire(EXEMPLES):
        ajouter(r["text"], {f2p[r["fault"]]: 1.0}, POIDS["fiche"], "fiche", f"fiche:{r['fault']}")
    inconnues = {p for x in lignes for p in x["cible"]} - pieces - {"autre"}
    if inconnues:
        raise SystemExit(f"pièces hors de la liste : {inconnues}")
    OUT.mkdir(parents=True, exist_ok=True)
    for nom, garder in (("train", False), ("val", True)):
        with (OUT / f"{nom}.jsonl").open("w", encoding="utf-8") as fo:
            for x in lignes:
                if x["val"] == garder:
                    fo.write(json.dumps({k: v for k, v in x.items() if k != "val"}, ensure_ascii=False) + "\n")
    corpus = OUT / "corpus.txt.gz"   # ne dépend pas du professeur : écrit une seule fois
    if not corpus.exists() or corpus.stat().st_mtime < (DISCUSSIONS / "a_lire.jsonl").stat().st_mtime:
        with gzip.open(corpus, "wt", encoding="utf-8", compresslevel=5) as fo:
            for r in lire(DISCUSSIONS / "a_lire.jsonl"):
                if not index[r["n"]].get("controle"):
                    fo.write(re.sub(r"\s*\n\s*", " ", r["t"]) + "\n")
    par_piece = Counter(max(x["cible"], key=x["cible"].get) for x in lignes if not x["val"])
    res = {"textes": dict(Counter("val" if x["val"] else "train" for x in lignes)),
           "origines": dict(Counter(x["origine"] for x in lignes)), "écartés": dict(bilan),
           "pièces": dict(par_piece.most_common()), "pièces sans exemple": sorted(pieces - set(par_piece))}
    (OUT / "bilan.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1)[:4000])


if __name__ == "__main__":
    main()
