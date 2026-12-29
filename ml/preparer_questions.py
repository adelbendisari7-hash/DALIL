"""Questions de précision : ce que les conducteurs ont vraiment répondu aux mécaniciens des forums (29/12/2026).

    python ml/preparer_questions.py ml/kaggle/_outputs/07_professeur_?/etiquettes_gemma4_?.jsonl \\
        ml/kaggle/_outputs/07_professeur_tpu/etiquettes_qwen38_complet.jsonl
    -> data/processed/questions/a_lire_q.jsonl   {"n", "t"} : la discussion COUPÉE AVANT LA SOLUTION, seul texte envoyé (privé)
    -> data/processed/questions/banque.json      les questions à rechercher (ml/questions_candidates.json)
    -> data/processed/questions/index_q.jsonl    {"n", "id", "piece", "jeu", ...} : reste sur le PC

Pourquoi : la bonne pièce est dans les dix premières 9 fois sur 10, mais en tête une fois sur deux. Un grand modèle relève dans
la discussion les réponses de l'auteur à une liste de questions fermées ; on en tire, pour chaque pièce, la fréquence de chaque
réponse, donc la question qui départage le mieux les pièces candidates.

Garde-fous contre la triche : le texte est coupé au message qui donne la solution (preuve relevée par les juges) ; des
mécaniciens on ne garde que les phrases interrogatives, sans leurs hypothèses ; la pièce trouvée n'est jamais envoyée. `jeu` :
« val » (validation de l'élève) et « controle » (mis de côté, jamais appris) servent à mesurer, « train » à apprendre.
Sortie hors git (textes de forums).
"""
from __future__ import annotations

import argparse
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

import preparer_eleve as E
from build_training_set import norm

OUT = E.ROOT / "data" / "processed" / "questions"
CANDIDATES = E.ROOT / "ml" / "questions_candidates.json"
MAX_Q, MAX_SUITE = 1500, 2200


# Numéro de châssis mal recopié (16 à 19 caractères) : le masquage de preparer_discussions.py n'attend que 17 caractères justes
CHASSIS = re.compile(r"\b(?=(?:[A-Z]*\d){5})(?=\w*[A-Z]{2})[A-Z0-9]{16,19}\b", re.IGNORECASE)


def couper_avant_solution(lignes: list[str], preuves: list[str]) -> list[str]:
    """Messages qui suivent la question, jusqu'au premier qui contient la preuve de la solution (exclu)."""
    cles = [p for p in (norm(x)[:40].strip() for x in preuves) if len(p) > 8]
    debut = next((i for i, x in enumerate(lignes) if x.startswith("QUESTION")), 0) + 1
    fin = next((i for i in range(debut, len(lignes)) if any(c in norm(lignes[i]) for c in cles)), len(lignes))
    return lignes[debut:fin]


def seulement_questions(message: str) -> str:
    """D'un mécanicien, on garde ce qu'il demande, pas ce qu'il suppose."""
    corps = message.split(":", 1)[-1]
    q = [x.strip() for x in re.findall(r"[^.?!\n]*\?", corps) if len(x.split()) >= 2]
    return "MÉCANICIEN DEMANDE : " + " ".join(q)[:300] if q else ""


def texte(vehicule: str, question: str, suite: list[str]) -> str:
    out, taille = [], 0
    for m in suite:
        m = m if m.startswith("AUTEUR") else seulement_questions(m)
        if m and taille + len(m) <= MAX_SUITE:
            out.append(m)
            taille += len(m)
    while out and not out[-1].startswith("AUTEUR"):   # une question restée sans réponse n'apprend rien
        out.pop()
    return CHASSIS.sub("[châssis]", "\n".join([x for x in (vehicule, "PREMIER MESSAGE : " + question[:MAX_Q]) if x]
                                              + (["SUITE :", *out] if out else [])))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("etiquettes", nargs="+")
    a = ap.parse_args()
    avis = defaultdict(list)
    for f in a.etiquettes:
        ancienne = Path(f).stem.endswith(E.ANCIENNE_LISTE)
        for r in E.lire(Path(f)):
            avis[r["n"]].append({**E.rattraper(r), "ancienne": ancienne})
    index = {r["n"]: r for nom in ("index.jsonl", "index_plus.jsonl") for r in E.lire(E.DISCUSSIONS / nom)}
    textes = {r["n"]: r["t"] for nom in ("a_lire.jsonl", "a_lire_plus.jsonl") for r in E.lire(E.DISCUSSIONS / nom)}
    val = {json.loads(x)["id"] for x in (E.OUT / "val.jsonl").open(encoding="utf-8") if x.strip()}
    cas = []
    for n, lot in avis.items():
        f = E.fusionner(lot) if n in index else None
        r = index.get(n)
        if not f or f["piece"] == "autre" or not f.get("plusieurs") or (r.get("corrige") and r["corrige"] != f["piece"]):
            continue
        lignes = textes[n].split("\n")
        suite = couper_avant_solution(lignes, [x.get("preuve") or "" for x in lot])
        t = texte(lignes[0] if lignes[0].startswith("VÉHICULE") else "", r["question"], suite)
        jeu = "controle" if r.get("controle") else "val" if r["id"] in val else "train"
        cas.append({"n": n, "id": r["id"], "piece": f["piece"], "etat": f["etat"], "jeu": jeu, "suite": "\nSUITE :" in t, "t": t})
    random.Random(7).shuffle(cas)
    # lecture interrompue = les plus utiles d'abord : jeux de mesure, puis pannes confirmées ou auteurs qui précisent
    cas.sort(key=lambda c: 0 if c["jeu"] != "train" else 1 if c["suite"] and c["etat"] == "confirmee" else 2 if c["suite"] else 3)
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "a_lire_q.jsonl").open("w", encoding="utf-8") as fo, (OUT / "index_q.jsonl").open("w", encoding="utf-8") as fi:
        for c in cas:
            fo.write(json.dumps({"n": c["n"], "t": c.pop("t")}, ensure_ascii=False) + "\n")
            fi.write(json.dumps(c, ensure_ascii=False) + "\n")
    banque = json.loads(CANDIDATES.read_text(encoding="utf-8"))["questions"]
    (OUT / "banque.json").write_text(json.dumps(banque, ensure_ascii=False), encoding="utf-8")
    print(len(cas), "discussions,", len(banque), "questions |", dict(Counter(c["jeu"] for c in cas)),
          "| avec suite", sum(c["suite"] for c in cas), "|", len({c["piece"] for c in cas}), "pièces")


if __name__ == "__main__":
    main()
