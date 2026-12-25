"""Cas anglais à faire lire par le professeur : il donne la pièce et réécrit les symptômes en français (25/12/2026).

    python ml/preparer_anglais.py [--telecharger]   # -> data/processed/discussions/a_lire_en.jsonl et index_en.jsonl

Sources, déjà au registre (data/SOURCES.md) :
- NHTSA, plaintes de conducteurs (États-Unis, domaine public), fichiers 2020-2024 et 2025-2026 : seulement celles qui
  racontent un diagnostic ou une réparation qui a marché ;
- Stack Exchange Mechanics (CC BY-SA 4.0, export du 31/12/2024) : question, réponse acceptée, réponses, commentaires absents.
Pourquoi : 31 des 81 pièces n'ont aucun vrai exemple français vérifié. Les textes produits en français restent des
traductions : ils comptent moins que les vrais messages, et aucun ne sert à mesurer.
"""
from __future__ import annotations

import argparse
import io
import json
import random
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "data"))

from pipeline.taxonomy_map import categories_en  # noqa: E402
from pipeline.sources.stackexchange import PROCEDURE_RE, SYMPTOM_RE, TAG_RE, strip_html  # noqa: E402

RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed" / "discussions"
NHTSA = "https://static.nhtsa.gov/odi/ffdd/cmpl/"
FICHIERS = ["COMPLAINTS_RECEIVED_2020-2024.zip", "COMPLAINTS_RECEIVED_2025-2026.zip"]
DEPART = 1_000_000   # numéros distincts de ceux des forums français
REPARE = re.compile(
    r"(replac\w+|install\w+)[^.]{0,120}\.?[^.]{0,80}(fixed|resolved|solved|no (more|further) (issue|problem)|"
    r"runs? (fine|great|good)|corrected|problem (went|is) (away|gone))|"
    r"(fixed|resolved|solved|corrected)[^.]{0,60}(by|after|when)[^.]{0,30}replac|"
    r"diagnos\w+[^.]{0,100}(fail|bad|defective|faulty|leak|broken|worn|cracked)", re.IGNORECASE)
# Marques présentes en Algérie ou à mécanique proche d'abord ; les autres sont plafonnées
PROCHES = {"HYUNDAI", "KIA", "TOYOTA", "NISSAN", "VOLKSWAGEN", "HONDA", "MAZDA", "BMW", "MERCEDES-BENZ", "MERCEDES BENZ",
           "AUDI", "SUZUKI", "MITSUBISHI", "FIAT", "MINI", "VOLVO", "CHEVROLET", "SUBARU"}
PLAFOND_AUTRES = 700
# Pièces que la table anglaise du pipeline ne connaît pas (absentes des sources de l'étape 6)
EN_PLUS = [(slug, re.compile(rx, re.IGNORECASE)) for slug, rx in [
    ("capteur-abs", r"abs sensor|wheel speed sensor"), ("frein-a-main", r"parking brake|hand ?brake|emergency brake"),
    ("boitier-prechauffage", r"glow plug (relay|module|controller)"), ("radiateur-chauffage", r"heater core"),
    ("robinet-chauffage", r"heater (control )?valve|blend door"), ("pneus", r"\bt[iy]res?\b[^.]{0,60}(worn|bald|crack|bulge|defect|replac)"),
    ("equilibrage", r"wheel balanc|balanc\w+ (the )?(wheels|tires)|out of balance"), ("valves-tpms", r"tpms|tire pressure sensor"),
    ("capteur-angle-volant", r"steering angle sensor"), ("contacteur-tournant", r"clock ?spring"),
    ("emetteur-embrayage", r"clutch (master|slave)|slave cylinder"),
    ("fusibles-cosses", r"blown fuse|bad ground|ground (wire|strap|cable)|loose (wire|connect|terminal)|corroded (terminal|connect|ground)|wiring harness|broken wire|relay"),
    ("durite-carburant", r"fuel (line|hose)"), ("segments", r"piston rings?"), ("joints-queue-soupape", r"valve (stem )?seals?"),
    ("filtre-particules", r"\bdpf\b|particulate filter")]]
PLAFOND_PIECE = 450   # cas lus en premier par pièce ; le reste suit, au hasard


def pieces_citees(t: str) -> list[str]:
    return list(dict.fromkeys([s for s, rx in EN_PLUS if rx.search(t)] + categories_en(t)))


def deja_vus() -> Counter:
    """Nombre d'exemples français vérifiés à la main par pièce : les pièces qui en manquent passent d'abord."""
    n = Counter()
    for nom in ("largus", "techniconnexion"):
        for c in json.loads((ROOT / "data" / nom / "causes_verifiees.json").read_text(encoding="utf-8"))["causes"]:
            n[c["part"]] += 1
    return n


def par_priorite(lignes: list[tuple]) -> tuple[list[tuple], int]:
    """Cas citant au moins une pièce de la liste ; au plus PLAFOND_PIECE par pièce la plus rare citée, puis le reste."""
    vus, pris, avant, apres = deja_vus(), Counter(), [], []
    for r in lignes:
        citees = pieces_citees(r[3])
        if not citees:
            continue
        rare = min(citees, key=lambda s: vus[s])
        pris[rare] += 1
        (avant if pris[rare] <= PLAFOND_PIECE and vus[rare] < 25 else apres).append(r)
    return avant + apres, len(avant)


def nhtsa(nom: str) -> list[tuple]:
    out, vus = [], set()
    with zipfile.ZipFile(RAW / "nhtsa" / "flat" / nom) as z:
        for ligne in io.TextIOWrapper(z.open(z.namelist()[0]), encoding="latin-1"):
            c = ligne.rstrip("\n").split("\t")
            if len(c) < 21 or c[1] in vus:
                continue
            vus.add(c[1])
            t = re.sub(r"\s+", " ", c[19].replace("The contact stated that ", "").replace("*TR", "")).strip()
            if 120 < len(t) < 1900 and REPARE.search(t):
                an = c[5] if c[5] != "9999" else ""
                out.append((f"nhtsa_complaints:{c[1]}", c[3], f"{c[3].title()} {c[4].title()} {an}".strip(), t))
    return out


def stackexchange() -> list[tuple]:
    questions, reponses = {}, {}
    for _, e in ET.iterparse(RAW / "stackexchange" / "mechanics" / "Posts.xml"):
        if e.tag != "row":
            continue
        a = e.attrib
        if a["PostTypeId"] == "1":
            questions[a["Id"]] = (a.get("Title", ""), strip_html(a.get("Body", "")), a.get("AcceptedAnswerId"), a.get("Tags", ""))
        elif a["PostTypeId"] == "2":
            reponses.setdefault(a["ParentId"], []).append((a["Id"], int(a.get("Score", 0)), strip_html(a.get("Body", ""))))
        e.clear()
    out = []
    for qid, (titre, corps, acceptee, tags) in questions.items():
        texte = f"{titre}. {corps}"
        if qid not in reponses or not SYMPTOM_RE.search(texte) or PROCEDURE_RE.search(titre) or "motorcycle" in tags:
            continue
        rep = sorted(reponses[qid], key=lambda r: (r[0] != acceptee, -r[1]))[:3]
        suite = "\n".join(("ACCEPTED ANSWER : " if i == acceptee else "ANSWER : ") + t[:900] for i, _, t in rep)
        mots = [x or y for x, y in TAG_RE.findall(tags)]
        out.append((f"stackexchange_mechanics:{qid}", "", " ".join(mots[:4]), f"{texte[:1800]}\n{suite}"))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--telecharger", action="store_true")
    args = ap.parse_args()
    for nom in FICHIERS:
        p = RAW / "nhtsa" / "flat" / nom
        if args.telecharger or not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(NHTSA + nom, p)
    with ProcessPoolExecutor(3) as pool:
        se = pool.submit(stackexchange)
        plaintes = [x for lot in pool.map(nhtsa, FICHIERS) for x in lot]
        se = se.result()
    rnd = random.Random(25)
    rnd.shuffle(plaintes)
    n, garde = Counter(), []
    for r in plaintes:
        n[r[1]] += 1
        if r[1] in PROCHES or n[r[1]] <= PLAFOND_AUTRES:
            garde.append(r)
    lignes = se + garde
    rnd.shuffle(lignes)
    lignes, premiers = par_priorite(lignes)
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "a_lire_en.jsonl").open("w", encoding="utf-8") as fa, (OUT / "index_en.jsonl").open("w", encoding="utf-8") as fi:
        for k, (rid, _, vehicule, t) in enumerate(lignes):
            tete = f"VEHICLE : {vehicule}\n" if vehicule else ""
            fa.write(json.dumps({"n": DEPART + k, "t": f"{tete}{t}"}, ensure_ascii=False) + "\n")
            fi.write(json.dumps({"n": DEPART + k, "id": rid, "vehicule": vehicule}, ensure_ascii=False) + "\n")
    print(f"{len(plaintes)} plaintes avec réparation, {len(garde)} gardées ; {len(se)} questions Stack Exchange ; "
          f"{len(lignes)} cas citant une pièce de la liste, dont {premiers} à lire d'abord (pièces rares), {(OUT / 'a_lire_en.jsonl').stat().st_size / 1e6:.0f} Mo")


if __name__ == "__main__":
    main()
