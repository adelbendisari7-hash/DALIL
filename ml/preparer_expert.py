"""Épreuve de l'« expert » : que répond un grand modèle qui n'a que la question, comme DALIL ? (01/01/2027)

    python ml/preparer_expert.py     -> data/processed/expert/taches.jsonl et pieces.json (envoyés, privé), index.jsonl (reste ici)
    kaggle_run.py dataset-expert, puis carnet 10_expert_tpu, puis python ml/evaluer_expert.py

Mêmes 779 questions jamais apprises que pour les questions de précision (`val`, `controle`), plusieurs conditions :
  seul            la question seule                       titre             les quelques mots du titre
  cas             + 10 cas résolus semblables             analyse_cas       + cas + classement de DALIL (version 6b)
  reflexion       la question, avec réflexion             tout_reflexion    tout, avec réflexion
  titre_cas       le titre + cas semblables               darija            300 phrases d'apprentissage à réécrire en darija
Les cas semblables viennent des discussions d'apprentissage seulement (jamais `val` ni `controle`). La pièce trouvée n'est jamais
dans une tâche. Sorties hors git (textes de forums).
"""
from __future__ import annotations

import json
import pickle
import random
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "backend"), str(ROOT / "ml")]
from preparer_discussions import masquer  # noqa: E402
from preparer_questions import CHASSIS  # noqa: E402

DATA = ROOT / "data" / "processed"
OUT = DATA / "expert"
NB_CAS = 10
COORDONNEES = re.compile(r"(?:\+?\d{2}[ .]?)?0\d(?:[ .-]?\d{2}){4}\b|[\w.+-]+@[\w-]+\.\w+|https?://\S+|www\.\S+")


PRENOM = re.compile(r"(je m.appelle|mon nom est|mon pr[ée]nom est)\s+[\w-]+", re.IGNORECASE)
NUMERO = re.compile(r"\b(?=(?:[A-Z]*\d){5})(?=\w*[A-Z]{2})[A-Z0-9]{15,20}\b")


def lire(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.open(encoding="utf-8") if x.strip()]


def propre(t: str) -> str:
    return NUMERO.sub("[numéro]", PRENOM.sub(r"\1 [prénom]", COORDONNEES.sub("[retiré]", CHASSIS.sub("[châssis]", masquer(t)))))


def pieces() -> list[dict]:
    fam = json.loads((ROOT / "data" / "seed" / "part_categories.json").read_text(encoding="utf-8"))["families"]
    return [{"slug": c["slug"], "nom": c["name_fr"], "famille": f["slug"]} for f in fam for c in f["children"]]


def discussions_apprises() -> list[dict]:
    """Une ligne par discussion d'apprentissage : question et pièce la plus probable selon les deux juges."""
    vus = {}
    for r in lire(DATA / "eleve" / "train.jsonl"):
        if r["origine"] in ("confirmee", "verifie", "probable"):
            vus[r["id"]] = {"id": r["id"], "texte": r["texte"], "piece": max(r["cible"], key=r["cible"].get),
                            "sur": r["origine"] != "probable"}
    return [r for r in vus.values() if r["piece"] != "autre"]


class Semblables:
    """Cas résolus les plus proches, par mots (TF-IDF) ; les causes confirmées passent devant à ressemblance voisine."""

    def __init__(self, base: list[dict]):
        from sklearn.feature_extraction.text import TfidfVectorizer
        self.base = base
        self.v = TfidfVectorizer(ngram_range=(1, 2), min_df=3, max_df=.3, sublinear_tf=True, strip_accents="unicode", max_features=400_000)
        self.a = self.v.fit_transform([r["texte"] for r in base]).T.tocsr()
        self.poids = np.array([1.15 if r["sur"] else 1.0 for r in base])

    def chercher(self, textes: list[str], k: int = NB_CAS) -> list[list[dict]]:
        out = []
        for i in range(0, len(textes), 100):
            s = np.asarray((self.v.transform(textes[i:i + 100]) @ self.a).todense()) * self.poids
            for ligne in s:
                o = np.argsort(-ligne)[:k]
                out.append([self.base[j] for j in o if ligne[j] > 0.05])
        return out


def analyses(textes: list[str]) -> dict[str, dict[str, float]]:
    """Classement des pièces par le mélange en service ; gardé d'une fois sur l'autre (quelques minutes de calcul)."""
    cache = OUT / "analyses.pkl"
    fait = pickle.loads(cache.read_bytes()) if cache.exists() else {}
    reste = [t for t in textes if t not in fait]
    if reste:
        from app.services.diagnosis.classifier import BlendedClassifier, load_classifier
        m = load_classifier(ROOT / "ml" / "artifacts" / "melange_v6b.joblib")
        m = BlendedClassifier(m.members, m.weights, m.main_part, m.version, m.short)   # au niveau des pièces
        for t in reste:
            fait[t] = m.predict_proba(t)
        cache.write_bytes(pickle.dumps(fait))
    return fait


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    noms = {p["slug"]: p["nom"] for p in pieces()}
    index = [r for r in lire(DATA / "questions" / "index_q.jsonl") if r["jeu"] in ("val", "controle")]
    brut = {r["n"]: r["t"] for r in lire(DATA / "questions" / "a_lire_q.jsonl")}
    titres = {r["n"]: r["titre"] for r in lire(OUT / "titres.jsonl")} if (OUT / "titres.jsonl").exists() else {}
    vehicule, message = {}, {}
    for r in index:
        avant, apres = brut[r["n"]].split("PREMIER MESSAGE : ", 1)
        vehicule[r["n"]], message[r["n"]] = avant.strip(), apres.split("\nSUITE :")[0].strip()
    base = Semblables(discussions_apprises())
    print(len(index), "questions,", len(titres), "titres,", len(base.base), "cas résolus", flush=True)
    bloc = lambda cas: "\n\nCAS RÉSOLUS SEMBLABLES :\n" + "\n".join(  # noqa: E731
        f"- {re.sub(r'\s+', ' ', c['texte'])[:330]} => {noms[c['piece']]}" + ("" if c["sur"] else " (probable)") for c in cas)
    ns = [r["n"] for r in index]
    cas_m = dict(zip(ns, base.chercher([message[n] for n in ns])))
    nt = [n for n in ns if n in titres]
    cas_t = dict(zip(nt, base.chercher([titres[n] for n in nt])))
    an = analyses([message[n] for n in ns])
    tete = lambda n, t: "\n".join(x for x in (vehicule[n], "MESSAGE DU CONDUCTEUR : " + t[:1500]) if x)  # noqa: E731
    avis = lambda t: "\n\nPREMIÈRE ANALYSE : " + ", ".join(  # noqa: E731
        f"{k} {100 * v:.0f} %" for k, v in sorted(an[t].items(), key=lambda x: -x[1])[:10])
    taches = [{"n": n, "mode": "seul", "t": tete(n, message[n])} for n in ns]
    taches += [{"n": n, "mode": "cas", "t": tete(n, message[n]) + bloc(cas_m[n])} for n in ns]
    taches += [{"n": n, "mode": "analyse_cas", "t": tete(n, message[n]) + bloc(cas_m[n]) + avis(message[n])} for n in ns]
    taches += [{"n": n, "mode": "titre", "t": tete(n, titres[n])} for n in nt]
    taches += [{"n": n, "mode": "titre_cas", "t": tete(n, titres[n]) + bloc(cas_t[n])} for n in nt]
    courts = [r for r in lire(DATA / "eleve" / "train.jsonl") if r["origine"] in ("court", "resume") and 4 <= len(r["texte"].split()) <= 40]
    dz = random.Random(1).sample(courts, 300)
    taches += [{"n": i, "mode": "darija", "t": r["texte"]} for i, r in enumerate(dz)]
    taches += [{"n": n, "mode": "reflexion", "effort": "low", "t": tete(n, message[n])} for n in ns]
    taches += [{"n": n, "mode": "tout_reflexion", "effort": "low", "t": tete(n, message[n]) + bloc(cas_m[n]) + avis(message[n])} for n in ns]
    with (OUT / "taches.jsonl").open("w", encoding="utf-8") as f:
        for t in taches:
            f.write(json.dumps({**t, "t": propre(t["t"])}, ensure_ascii=False) + "\n")
    (OUT / "pieces.json").write_text(json.dumps(pieces(), ensure_ascii=False), encoding="utf-8")
    with (OUT / "index.jsonl").open("w", encoding="utf-8") as f:
        for r in index:
            f.write(json.dumps({**r, "cas": [c["piece"] for c in cas_m[r["n"]]]}, ensure_ascii=False) + "\n")
        for i, r in enumerate(dz):
            f.write(json.dumps({"n": i, "jeu": "darija", "id": r["id"], "texte": r["texte"], "cible": r["cible"]}, ensure_ascii=False) + "\n")
    from collections import Counter
    print(Counter(t["mode"] for t in taches), "plus long :", max(len(t["t"]) for t in taches), "caractères")


if __name__ == "__main__":
    main()
