"""Jeu d'entraînement de l'« élève » : le petit modèle français qui trouve la pièce depuis la question seule (25/12/2026).

    python ml/preparer_eleve.py ml/kaggle/_outputs/07_professeur_a/etiquettes_gemma4_a.jsonl [autres fichiers ...]
    -> data/processed/eleve/train.jsonl, val.jsonl   {"texte", "cible": {pièce: part}, "poids", "origine", "id"}
    -> data/processed/eleve/corpus.txt.gz            discussions françaises à lire librement (sans les cas de contrôle)
    -> data/processed/eleve/bilan.json               ce qui a été gardé et écarté

Chaque discussion lue par le professeur donne jusqu'à deux textes : la question du forum telle quelle, et les symptômes
résumés en une ou deux phrases (longueur habituelle des questions posées à DALIL). S'y ajoutent, avec un poids faible, deux
textes courts (titre de la discussion, premier symptôme du résumé) : les conducteurs écrivent souvent cinq mots. La réponse à apprendre est souple : la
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
import unicodedata
from collections import Counter, defaultdict
from functools import lru_cache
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
POIDS = {"verifie": 2.0, "confirmee": 1.0, "probable": 0.35, "resume": 0.7, "resume_en": 0.5, "fiche": 1.0, "court": 0.35}
PART_AUTRES = 0.15       # part de la réponse laissée aux autres pièces à vérifier
VAL_POUR_MILLE = 50


# Causes que le professeur a rangées dans « autre » alors que la pièce est dans la liste : noms exacts seulement, relevés à
# la main (25/12/2026). La recherche par mots serait trop large (« durite d'air » n'est pas une durite d'eau).
RATTRAPAGE = {
    "ampoules": "ampoule|ampoules", "contacteur-tournant": "contacteur tournant", "ventilateur-radiateur": "motoventilateur",
    "cremaillere": "cremaillere|cremaillere de direction|boitier de direction", "joint-culasse": "culasse|joint de culasse",
    "durite-refroidissement": "durite de refroidissement|durites de refroidissement", "demarreur": "demarreur|lanceur de demarreur",
    "pompe-direction": "pompe de direction assistee", "cardans": "cardan|cardans|soufflet de cardan|joint de cardan",
    "compresseur-clim": "compresseur de clim|compresseur clim|compresseur de climatisation",
    "triangles": "bras de suspension|triangle de suspension|triangles de suspension", "support-moteur": "support moteur|supports moteur",
    "rotules-direction": "rotule de direction|rotules de direction", "kit-embrayage": "embrayage|butee d embrayage",
    "papillon-motorise": "boitier papillon|papillon motorise|corps de papillon|papillon", "turbocompresseur": "turbo",
    "bougies-allumage": "bougie|bougies|bougies d allumage", "huile-moteur": "huile moteur", "catalyseur": "catalyseur|pre catalyseur",
    "joint-cache-culbuteurs": "joint de cache culbuteurs|joint de cache culbuteur|joints de cache culbuteurs|joint cache culbuteurs",
    "robinet-chauffage": "robinet de chauffage|electrovanne de chauffage|vanne de chauffage", "pneus": "pneu|pneus",
    "injecteurs": "injecteur|injecteurs|joint d injecteur|injecteur monopoint", "debitmetre": "debitmetre|debitmetre d air",
    "etrier-frein": "etrier de frein|etriers de frein", "volant-moteur": "volant moteur", "thermostat": "thermostat|boitier de thermostat",
    "filtre-air": "filtre a air", "filtre-huile": "filtre a huile", "bobine-allumage": "bobine d allumage|bobines d allumage",
    "vanne-egr": "vanne egr|joint vanne egr", "capteur-cliquetis": "capteur de cliquetis", "condenseur": "condenseur",
    "pompe-carburant": "pompe de gavage|pompe a carburant|pompe de carburant", "segments": "segmentation|segments",
    "galet-tendeur": "galet tendeur|tendeur de courroie", "machoires-frein": "machoires frein|freins a tambour",
    "pompe-eau": "pompe a eau", "disques-frein": "disque de frein|disques de frein", "frein-a-main": "frein a main|frein de parking",
    "capteur-vilebrequin": "capteur pmh|capteur regime moteur|capteur vilebrequin", "boite-vitesses": "boite de vitesses",
    "sonde-lambda": "sonde lambda", "flexible-frein": "flexible de frein", "capteur-arbre-came": "capteur arbre a cames",
    "filtre-carburant": "filtre a gasoil|filtre a carburant", "biellette-stabilisatrice": "barre stabilisatrice",
    "regulateur-pression": "regulateur de pression", "silencieux": "silencieux", "liquide-frein": "liquide de frein",
    "joints-queue-soupape": "joints de soupapes|joints de soupape|joints de queue de soupape", "capteur-abs": "capteur abs",
    "fusibles-cosses": "centrale clignotante|faisceau electrique", "vase-expansion": "bouchon de vase|bouchon de vase d expansion",
    "radiateur-chauffage": "radiateur de chauffage", "sonde-temperature": "sonde de temperature|thermocontact", "radiateur": "radiateur",
    "durite-carburant": "durite de carburant",
}
# Pièces ajoutées à la liste le 25/12/2026, après la première lecture (carnets a, b, c) : le professeur les avait écrites en
# toutes lettres dans « autre ». Motifs sur le nom seul, du plus précis au plus général ; le premier qui convient gagne.
NOUVELLES = [(piece, re.compile(motif)) for piece, motif in (
    ("direction-electrique", r"colonne de direction|direction assistee.*electrique|(module|moteur|calculateur|boitier).*direction"),
    ("bloc-abs", r"\b(bloc|module|calculateur|boitier|pompe)\b.*\babs\b|^bloc hydraulique$"),
    ("servofrein", r"servo ?frein|master ?vac|assistance de frein|^(joint |support )?(de )?pompe a (vide|depression)$"),
    ("contacteur-frein", r"(contacteur|interrupteur).*\b(frein|stop)\b(?!.* main| de parking)|capteur de pedale de frein"),
    ("neiman", r"neiman|(contacteur|contact).*\b(cle|allumage|demarrage)\b|barillet de contact|antivol de direction"),
    ("antidemarrage-cle", r"anti ?demarrage|transpondeur|\bcles?\b|telecommande|immobili|carte (mains|de demar)"),
    ("leve-vitre", r"leve ?(vitre|glace)|vitre electrique|moteur de vitre|(cable|mecanisme|interrupteur).*vitre"),
    ("essuie-glace", r"essuie|lave ?glace"),
    ("serrure-porte", r"serrure|centralisation|verrouillage|poignee|fermeture centralisee"),
    ("commodo", r"com+od[oe]|warning|commande.*(clignotant|phare)"),
    ("ventilation-habitacle", r"pulseur|resistance (de |du |d )?(ventil|chauffage)|(moteur|module|commande|relais) (de |du )?ventilation|"
                              r"ventilateur.*(chauffage|habitacle|interieur)"),
    ("jauge-carburant", r"(jauge|sonde|flotteur|capteur de niveau)(?!.*(huile|gaz|optique|additif|temperature|lambda|pression)).*"
                        r"(carburant|essence|gas ?oil|reservoir|niveau)"),
    ("capteur-pression-huile", r"(capteur|sonde|contacteur).*pression.*huile|mano\w*.*huile"),
    ("capteur-vitesse", r"capteur de vitesse$|capteur de vitesse (du )?vehicule|prise tachy"),
    ("compteur", r"^(?!ampoule|retro).*(compteur(?! de vidange)|tableau de bord|combine)"),
    ("allumeur", r"\ballumeur|\bdelco|faisceau (d allumage|de bougie|haute)|(fils?|cables?) (de |d )(bougie|allumage|haute)|"
                 r"module d allumage|\brupteur|vis platinee|^tete d allumage"),
    ("carburateur", r"carburateur|gicleur"),
    ("poulie-damper", r"damper|poulie (de )?vilebrequin|^poulie$"),
    ("commande-vitesses", r"tringlerie(?!.*embrayage)|levier de vitesse|(cable|commande|biellette|selecteur)s?.*(vitesse|boite|selection)"),
    ("joints-huile", r"joints? sp[iy]|carter|refroidisseur d huile|echangeur.*huile|reniflard|fuite d huile|joints? de vilebrequin|"
                     r"bouchon de vidange"),
    ("durite-air-turbo", r"(durite|tuyau|tube|flexible|conduit|manchon)(?!.*(graissage|huile)).*(turbo|air|admission|depression|vide|suralim)|"
                         r"prise d air|intercooler|joint.*admission"),
    ("electrovanne-turbo", r"electrovanne.*(turbo|purge|canister|n75|suralim)|^electrovanne$|wastegate|geometrie (variable|du turbo)"),
    ("moteur-interne", r"^(?!.*(courroie|capteur|silentbloc|poulie|electrovanne)).*(soupape|bielles?\b|coussinet|poussoir|"
                       r"arbres? a cames?|vilebrequin|piston|culbuteur|pompe a huile|linguet)|^(bloc )?moteur( casse| hs| serre)?$"),
    ("calculateur", r"calculateur(?!.*(airbag|clim))|\b(ecu|bsi|bsm|uch|ecm|pcm)\b|boitier electronique"),
)]
PAR_NOM = {nom: piece for piece, noms in RATTRAPAGE.items() for nom in noms.split("|")}
AJOUTEES = {piece for piece, _ in NOUVELLES}
ANCIENNE_LISTE = ("gemma4_a", "gemma4_b", "gemma4_c")   # lectures faites avant l'ajout de ces pièces à la liste
# résumés où le professeur dit qu'il n'y a rien à résumer
SANS_SYMPTOME = re.compile(r"^(l.auteur|le conducteur|l.utilisateur)\b|ne décrit pas|aucun symptôme (décrit|précis|mentionné)", re.I)


def rattraper(avis: dict) -> dict:
    """« autre » + nom écrit d'une pièce de la liste -> cette pièce."""
    if avis.get("piece") != "autre":
        return avis
    nom = unicodedata.normalize("NFKD", (avis.get("autre") or "").lower()).encode("ascii", "ignore").decode()
    nom = re.sub(r"[^a-z0-9]+", " ", nom).strip()
    piece = PAR_NOM.get(nom) or next((p for p, motif in NOUVELLES if motif.search(nom)), None)
    return {**avis, "piece": piece} if piece else avis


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


VIDES = set("""probleme problemes prob pb pbs panne pannes souci soucis question questions aide help sos urgent besoin svp merci
bonjour salut avis conseil conseils voiture auto vehicule moteur diesel essence hdi tdi dci cdi avec sans pour dans mon mon ma mes sur
une des les qui que est pas plus apres depuis quand comment pourquoi tres""".split())


@lru_cache
def mots_vehicules() -> frozenset[str]:
    """Marques et modèles : « problème clio 2 » ne dit rien de la panne."""
    marques = json.loads((ROOT / "data" / "seed" / "vehicles.json").read_text(encoding="utf-8"))
    return frozenset(w for w in re.findall(r"[a-z0-9]+", norm(json.dumps(marques, ensure_ascii=False))) if len(w) > 2)


def courts(question: str, resume: str) -> list[str]:
    """Titre de la discussion et premier symptôme du résumé, s'ils disent quelque chose de la panne."""
    out = []
    titre = question.split(". ")[0].strip()
    utiles = [w for w in re.findall(r"[a-z]{3,}", norm(titre)) if w not in VIDES and w not in mots_vehicules()]
    if titre != question and 2 <= len(titre.split()) <= 12 and len(set(utiles)) >= 2:
        out.append(titre)
    debut = re.split(r", | et (?=le |la |les |un |une |l'|elle |il )|(?<=[.;!?])\s", resume)[0].strip(" .,;")
    if 5 <= len(debut.split()) <= 10 and len(resume.split()) > len(debut.split()) + 3:
        out.append(debut)
    return out


def fusionner(avis: list[dict]) -> dict | None:
    """Un avis par professeur. Accord : on garde, un peu plus fort ; désaccord sur une panne confirmée : réponse partagée."""
    avis = [a for a in avis if a.get("etat") in ("confirmee", "probable") and a.get("piece") not in (None, "aucune")]
    if not avis:
        return None
    if any(a["piece"] != "autre" for a in avis):   # « autre » n'est pas un désaccord : l'autre juge a su nommer la pièce
        avis = [a for a in avis if a["piece"] != "autre"]
    if any(a["piece"] in AJOUTEES and not a.get("ancienne") for a in avis):   # pièce que l'ancienne liste n'offrait pas
        avis = [a for a in avis if a["piece"] in AJOUTEES or not a.get("ancienne")]
    pieces = Counter(a["piece"] for a in avis)
    conf = [a for a in avis if a["etat"] == "confirmee"]
    premier = (conf or avis)[0]
    if len(pieces) == 1:
        poids = POIDS["confirmee" if conf else "probable"] * (1.25 if len(avis) > 1 else 1.0)
        return {**premier, "cible": cible(premier["piece"], premier.get("possibles", [])), "poids": poids, "accord": True,
                "plusieurs": len(avis) > 1}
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
        ancienne = Path(f).stem.endswith(ANCIENNE_LISTE)
        for r in lire(Path(f)):
            avis[r["n"]].append({**rattraper(r), "ancienne": ancienne})
    pieces = set(taxonomy()["parent"])
    interdits = test_texts()
    for p in (ROOT / "data" / "test_prive").glob("*.jsonl"):
        interdits |= {norm(r.get("text", "")) for r in lire(p)}
    lignes, bilan, vus = [], Counter(), set()

    def ajouter(texte, c, poids, origine, rid, val=False, accord=False):
        cle = norm(texte)
        if len(cle) < 12 or cle in interdits or cle in vus:
            bilan["écarté : texte vide, déjà vu ou dans un jeu de test"] += 1
            return
        vus.add(cle)
        lignes.append({"texte": texte, "cible": c, "poids": round(poids, 3), "origine": origine, "id": rid, "val": val, "accord": accord})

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
            ajouter(r["question"], f["cible"], f["poids"], f["etat"], r["id"], val, f.get("plusieurs", False))
        resume = (f.get("symptomes") or "").strip()
        if SANS_SYMPTOME.search(resume):
            bilan["résumé écarté : pas de symptôme"] += 1
        elif resume and f["piece"] in categories_fr(resume):
            bilan["résumé écarté : nomme la pièce"] += 1
        elif resume:
            poids = f["poids"] * POIDS["resume" if francais else "resume_en"]
            ajouter(resume, f["cible"], poids, "resume" if francais else "resume_en", r["id"], val)
        if francais and not val:
            for texte in courts(r["question"], "" if SANS_SYMPTOME.search(resume) else resume):
                ajouter(texte, f["cible"], f["poids"] * POIDS["court"], "court", r["id"])
    f2p = {f["slug"]: max(f["parts"].items(), key=lambda x: x[1])[0]
           for f in json.loads((ROOT / "data" / "seed" / "faults.json").read_text(encoding="utf-8"))["faults"]}
    for r in lire(EXEMPLES):
        ajouter(r["text"], {f2p[r["fault"]]: 1.0}, POIDS["fiche"], "fiche", f"fiche:{r['fault']}")
    assert (connues := set(RATTRAPAGE) | {p for p, _ in NOUVELLES}) <= pieces, connues - pieces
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
