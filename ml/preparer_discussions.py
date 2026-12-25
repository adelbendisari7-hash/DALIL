"""Discussions complètes et anonymisées des deux forums, à faire lire par le modèle « professeur » (25/12/2026).

    DALIL_LARGUS_AUTORISATION="..." DALIL_TECHNICONNEXION_AUTORISATION="..." python ml/preparer_discussions.py \\
        --largus-db C:/.../largus_pannes.db --techniconnexion-dir C:/.../ml_ready
    -> data/processed/discussions/a_lire.jsonl   {"n", "t"} : numéro neutre et texte, seul fichier envoyé sur Kaggle (privé)
    -> data/processed/discussions/index.jsonl    {"n", "id", "niveau", "corrige", "question", "vehicule"} : reste sur le PC

Pourquoi : la question seule ne dit pas quelle pièce était en cause ; la suite de la discussion le dit souvent (réponses,
puis retour de l'auteur). Un grand modèle ouvert lit tout et donne la cause ; un petit modèle français apprend ensuite à
la retrouver depuis la question seule (voir ml/README.md).

Ordre de lecture (`niveau`) : 0 cas déjà vérifiés à la main, tirés au hasard, pour mesurer le professeur dès le début ;
1 l'auteur revient avec une tournure de solution ; 2 l'auteur revient ; 3 il ne revient pas mais on lui a répondu
(avis « probable » au mieux). À l'intérieur d'un niveau, l'ordre est tiré au hasard : une lecture interrompue reste un
échantillon correct.

Garde-fous : aucun cas de data/test_prive/ (identifiants et textes) ; `controle` = discussions tirées ici une fois pour
toutes, mises de côté pour un contrôle final relu à la main, jamais entraînées ; pseudonymes, e-mails, liens,
téléphones et plaques masqués ; rien de ce dossier n'entre dans git.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "data"))
sys.path.insert(0, str(ROOT / "ml"))

from build_training_set import norm, test_texts  # noqa: E402
from pipeline.sources import largus as L, techniconnexion as T  # noqa: E402

OUT = ROOT / "data" / "processed" / "discussions"
MAX_QUESTION, MAX_REPONSE, MAX_AUTEUR, MAX_TOTAL = 1800, 350, 900, 5200
N_CORRIGE, CONTROLE_PAR_MILLE = 300, 12


# Numéros de châssis et anciennes plaques (« 1234 AB 13 ») : ils désignent une voiture précise, donc son propriétaire
IMMAT = [(re.compile(r"\b(?=[A-Z]*\d)(?=\w*[A-Z])(?=(?:[A-Z]*\d){5})[A-Z0-9]{17}\b"), "[châssis]"),
         (re.compile(r"\b(?=\w*\d{4})(?=\w*[a-z])(?!\w*dsc)[vwstzyj][a-z0-9]{16}\b", re.IGNORECASE), "[châssis]"),
         (re.compile(r"\b\d{3,4}[ -]?(?!HDI|TDI|SDI|DCI|CDI|JTD|CRD|HP|CV|KM|CH|CC|NM)[A-Z]{2,3}[ -]?(\d{2}|2A|2B)\b"), "[plaque]"),
         (re.compile(r"\b[A-Z]{2}-\d{3}-[A-Z]{2}\b"), "[plaque]")]


def masquer(t: str) -> str:
    for pat, label in IMMAT:
        t = pat.sub(label, t)
    return t


def sans_citations(question: str, suite: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Retire des réponses les messages précédents recopiés en tête (le forum L'Argus colle la citation au texte)."""
    corps = question.split(". ", 1)[-1]
    avant, out = [re.sub(r"\s+", " ", x).strip() for x in (question, corps)], []
    for role, texte in suite:
        t = re.sub(r"\s+", " ", texte).strip()
        for a in sorted(avant, key=len, reverse=True):
            i = t.find(a) if len(a) >= 40 else -1
            if 0 <= i < 60:
                t = (t[:i] + t[i + len(a):]).strip()
        avant.append(t)
        if t:
            out.append((role, t))
    return out


def couper(t: str, n: int) -> str:
    t = re.sub(r"\s*\n\s*", " ", t or "").strip()
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + " […]"


def discussion(vehicule: str, question: str, suite: list[tuple[str, str]]) -> str:
    """Texte lu par le professeur. `suite` = [(rôle, message)] ; si c'est trop long, on retire d'abord les réponses du
    milieu : la cause est presque toujours donnée par l'auteur ou dans les derniers messages."""
    msgs = [[role, couper(t, MAX_AUTEUR if role == "AUTEUR" else MAX_REPONSE)] for role, t in suite if len(t.strip()) > 2]
    place = MAX_TOTAL - min(len(question), MAX_QUESTION)
    garder = set()
    # priorité : messages de l'auteur du dernier au premier, puis les réponses de la dernière à la première
    ordre = [i for i in reversed(range(len(msgs))) if msgs[i][0] == "AUTEUR"] + \
            [i for i in reversed(range(len(msgs))) if msgs[i][0] != "AUTEUR"]
    for i in ordre:
        n = len(msgs[i][1]) + 12
        if n <= place:
            garder.add(i)
            place -= n
    corps = "\n".join(f"{msgs[i][0]} : {msgs[i][1]}" for i in sorted(garder))
    tete = f"VÉHICULE : {vehicule}\n" if vehicule else ""
    return f"{tete}QUESTION : {couper(question, MAX_QUESTION)}\n{corps}"


def lire_largus(db: str, part: int = 0, parts: int = 1):
    if not os.environ.get("DALIL_LARGUS_AUTORISATION", "").strip():
        raise SystemExit("DALIL_LARGUS_AUTORISATION non renseignée (accord de L'Argus)")
    con = L._connect(db)
    messages: dict[str, list] = {}
    for tid, num, auteur, texte in con.execute("SELECT topic_id, post_number, author, content FROM messages "
                                                "WHERE CAST(topic_id AS INTEGER) % ? = ? ORDER BY id", (parts, part)):
        messages.setdefault(tid, []).append((L.post_number({"post_number": num}), auteur or "", texte or ""))
    for row in con.execute("SELECT * FROM topics WHERE CAST(topic_id AS INTEGER) % ? = ?", (parts, part)):
        t = dict(row)
        posts = messages.get(t["topic_id"], [])
        if L.clean_category(t.get("symptom_category")) in L.NOT_A_FAULT:
            continue
        noms = {t.get("author") or ""} | {a for _, a, _ in posts}
        titre, corps = t.get("title") or "", L.strip_boilerplate(t.get("problem_description") or "")
        question = L.scrub(f"{titre}. {corps}", noms).strip(" .")
        suite = [("AUTEUR" if a == t.get("author") else "RÉPONSE", L.scrub(x, noms)) for n, a, x in posts if n > 1]
        v = L._vehicle(t)
        declare = v["declared"] or " ".join(x for x in (v["make"], v["model"]) if x)
        yield f"largus_forum:{t['topic_id']}", question, couper(declare, 90), suite, T.is_diagnostic(titre, corps, False)
    con.close()


def lire_techniconnexion(dossier: str, part: int = 0, parts: int = 1):
    if not os.environ.get("DALIL_TECHNICONNEXION_AUTORISATION", "").strip():
        raise SystemExit("DALIL_TECHNICONNEXION_AUTORISATION non renseignée (accord des administrateurs)")
    d = Path(dossier)
    posts = T._read_posts(d / "posts_with_metadata.jsonl", part, parts)
    for line in (d / "dataset_full.jsonl").open(encoding="utf-8"):
        if not line.strip():
            continue
        t = json.loads(line)
        ps = posts.get(t["topic_id"], [])
        if not ps:
            continue
        auteur, noms = ps[0]["author"], {p["author"] for p in ps}
        titre, premier = T.scrub(t.get("symptom_title") or "", noms), T.scrub(ps[0]["text"], noms)
        suite = []
        for p in ps[1:]:
            if p["author"] != auteur and T.CLOSURE.search(p["text"]):
                continue   # formule de clôture d'un modérateur
            role = "AUTEUR" if p["author"] == auteur else ("MÉCANICIEN" if p["rank"] in T.EXPERT_RANKS else "RÉPONSE")
            suite.append((role, T.scrub(p["text"], noms)))
        v = T._vehicle(t)
        vehicule = " ".join(str(x) for x in (v["make"], v["model"], v["engine"], v["fuel"], v["year"]) if x)
        diag = T.is_diagnostic(t.get("symptom_title") or "", premier, bool(t.get("is_resolved_section")))
        yield f"techniconnexion:{t['topic_id']}", f"{titre}. {premier}".strip(" ."), couper(vehicule, 90), suite, diag


def lot(tache: tuple) -> list[tuple]:
    """Un morceau d'une source, dans son propre processus : texte lu par le professeur déjà composé."""
    source, chemin, part, parts = tache
    lecteur = lire_largus(chemin, part, parts) if source == "largus" else lire_techniconnexion(chemin, part, parts)
    out = []
    for rid, question, vehicule, suite, diag in lecteur:
        question, vehicule = masquer(question), masquer(vehicule)
        suite = sans_citations(question, [(r, masquer(x)) for r, x in suite])
        siens = [x for r, x in suite if r == "AUTEUR"]
        niveau = 3 if not siens else 1 if any(L.SOLUTION_CUE.search(x) for x in siens) else 2
        out.append((rid, question, vehicule, niveau, diag, any(r != "AUTEUR" for r, _ in suite),
                    norm(question), discussion(vehicule, question, suite) if diag else ""))
    return out


def corriges() -> dict[str, str]:
    """Cas vérifiés à la main qui servent à l'entraînement (jamais ceux des jeux de contrôle)."""
    out = {}
    for nom in ("largus", "techniconnexion"):
        for c in json.loads((ROOT / "data" / nom / "causes_verifiees.json").read_text(encoding="utf-8"))["causes"]:
            if not c.get("controle"):
                out[c["id"]] = c["part"]
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--largus-db", default=os.environ.get("DALIL_LARGUS_DB"))
    ap.add_argument("--techniconnexion-dir", default=os.environ.get("DALIL_TECHNICONNEXION_DIR"))
    ap.add_argument("--graine", type=int, default=25)
    args = ap.parse_args()
    interdits_id, interdits_txt = set(), test_texts()
    for p in (ROOT / "data" / "test_prive").glob("*.jsonl"):
        for line in p.read_text(encoding="utf-8").split(chr(10)):
            if line.strip():
                r = json.loads(line)
                interdits_id.add(r.get("source_id"))
                interdits_txt.add(norm(r.get("text", "")))
    cor = corriges()
    rnd = random.Random(args.graine)
    lignes, vus, ecartes = [], set(), Counter()
    taches = [("techniconnexion", args.techniconnexion_dir, k, 8) for k in range(8)] + \
             [("largus", args.largus_db, k, 4) for k in range(4)]
    with ProcessPoolExecutor(8) as pool:
        lots = list(pool.map(lot, taches))
    for rid, question, vehicule, niveau, diag, repondu, cle, texte in sorted((r for x in lots for r in x), key=lambda r: r[0]):
        if rid in interdits_id or cle in interdits_txt:
            ecartes["jeux de test"] += 1
        elif not diag or len(cle) < 25:
            ecartes["pas une panne"] += 1
        elif cle in vus:
            ecartes["doublon"] += 1
        elif not repondu:
            ecartes["sans réponse"] += 1
        else:
            vus.add(cle)
            h = int(hashlib.sha1(("controle" + rid).encode()).hexdigest(), 16)
            controle = niveau < 3 and rid not in cor and h % 1000 < CONTROLE_PAR_MILLE
            lignes.append({"id": rid, "niveau": niveau, "corrige": cor.get(rid), "controle": controle,
                           "question": question[:2000], "vehicule": vehicule, "texte": texte})
    connus = sorted((r for r in lignes if r["corrige"]), key=lambda r: r["id"])
    for r in rnd.sample(connus, min(N_CORRIGE, len(connus))):
        r["niveau"] = 0
    rnd.shuffle(lignes)
    lignes.sort(key=lambda r: r["niveau"])
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "a_lire.jsonl").open("w", encoding="utf-8") as fa, (OUT / "index.jsonl").open("w", encoding="utf-8") as fi:
        for n, r in enumerate(lignes):
            fa.write(json.dumps({"n": n, "t": r.pop("texte")}, ensure_ascii=False) + "\n")
            fi.write(json.dumps({"n": n, **r}, ensure_ascii=False) + "\n")
    taille = (OUT / "a_lire.jsonl").stat().st_size / 1e6
    print("écartés :", dict(ecartes))
    print("par niveau :", dict(sorted(Counter(r["niveau"] for r in lignes).items())),
          "| par source :", dict(Counter(r["id"].split(":")[0] for r in lignes)))
    print(f"{len(lignes)} discussions ({taille:.0f} Mo), {sum(r['controle'] for r in lignes)} mises de côté pour le contrôle, "
          f"{len(connus)} déjà vérifiées")


if __name__ == "__main__":
    main()
