# « Expert » (01/01/2027) : le grand modèle répond comme DALIL, avec la question SEULE (jamais la suite de la discussion).
# Sert à savoir ce qu'on peut espérer au mieux, et si des cas résolus semblables ou une réflexion aident. Suite de
# professeur.py et professeur_tpu.py (même serveur). Entrée : jeu privé « dalil-expert » (ml/preparer_expert.py) ;
# sortie : expert_qwen38.jsonl, des codes de pièces (et, pour le mode « darija », les phrases réécrites).
CONSIGNES_EXPERT = """Tu es un mécanicien automobile très expérimenté. Un conducteur décrit sa panne. Donne les pièces le plus probablement en cause, de la plus probable à la moins probable, comme si tu devais parier sur ce que le garage finira par changer ou réparer.

Règles :
- Tiens compte de la fréquence réelle des pannes, du véhicule (carburant, âge, défauts connus de ce modèle) et de tous les symptômes et contrôles déjà faits. Une pièce déjà changée sans effet n'est plus en cause.
- Fil coupé, faux contact, oxydation, masse, cosse, relais ou fusible : "fusibles-cosses".
- Si des CAS RÉSOLUS sont donnés, ce sont de vraies pannes proches avec la pièce finalement en cause : sers-t'en comme d'une expérience de garage, sans les suivre quand les symptômes diffèrent.
- Si une PREMIÈRE ANALYSE est donnée, c'est le classement d'un autre outil, juste en premier une fois sur deux : corrige-le quand les symptômes le contredisent.

Réponds seulement par un objet JSON : {"pieces": [["code", probabilité de 0 à 100], ...]} avec 5 codes différents de la liste.

Liste des pièces (code = nom) :
"""
CONSIGNES_DARIJA = """Tu es algérien, d'Oran. On te donne ce qu'un conducteur dit de sa voiture, en français. Réécris-le comme un Algérien l'écrirait sur son téléphone : darija algérienne naturelle (pas marocaine, pas d'arabe littéraire), avec les mots français que les Algériens gardent pour la mécanique. N'ajoute aucun symptôme, n'en oublie aucun, ne nomme aucune pièce qui n'est pas dans le texte.

Réponds seulement par un objet JSON : {"arabe": "darija en lettres arabes", "latin": "la même phrase en lettres latines (arabizi, avec 3, 7, 9)", "standard": "la même chose en arabe standard simple"}"""


class Expert(ProfesseurTPU if "ProfesseurTPU" in globals() else object):
    def __init__(self, pieces, places, effort=None, darija=False):
        self.places, self.effort, self.darija = places, effort, darija
        self.codes = {p["slug"] for p in pieces}
        self.consignes = CONSIGNES_DARIJA if darija else CONSIGNES_EXPERT + "\n".join(f"{p['slug']} = {p['nom']}" for p in pieces)

    def verifier(self, t):
        m = re.search(r"\{.*\}", t.split("</think>")[-1], re.S)
        try:
            d = json.loads(m.group(0))
            if self.darija:
                return {k: str(d[k])[:600] for k in ("arabe", "latin", "standard")}
            vus = {}
            for code, p in d["pieces"]:
                if code in self.codes and code not in vus:
                    vus[code] = float(p)
            return {"pieces": list(vus.items())[:5]} if vus else {"illisible": t[-120:]}
        except (AttributeError, ValueError, KeyError, TypeError):
            return {"illisible": t[-120:]}


def main_expert(depot="Qwen/Qwen3.8-27B", heures=5.0, travail="/kaggle/working"):
    t0 = time.time()
    if not tpu_present():
        raise SystemExit("pas de TPU dans cette session")
    entree = next(r for r, _, f in os.walk("/kaggle/input") if "taches.jsonl" in f)
    taches = [json.loads(x) for x in open(f"{entree}/taches.jsonl", encoding="utf-8") if x.strip()]
    pieces = lire_pieces(f"{entree}/pieces.json")
    os.environ["HF_XET_HIGH_PERFORMANCE"] = "1"
    from huggingface_hub import snapshot_download
    modele = snapshot_download(depot, allow_patterns=["*.safetensors", "*.json", "*.txt", "*.jinja"], local_dir="/tmp/modele",
                               max_workers=16)
    serveur, installee = None, None
    for version, places, jetons in ESSAIS_SERVEUR:
        if version != installee and not installer_vllm(version):
            continue
        installee = version
        serveur = lancer_vllm(modele, places, jetons)
        if serveur:
            break
    if not serveur:
        raise SystemExit("aucun réglage du serveur ne marche")
    for mode in dict.fromkeys(t["mode"] for t in taches):   # les modes rapides d'abord : l'ordre du fichier
        lot = [t for t in taches if t["mode"] == mode]
        lecteur = Expert(pieces, places + places // 4, lot[0].get("effort"), mode == "darija")
        passer(lecteur, lot, f"{travail}/expert_qwen38_{mode}.jsonl", t0 + heures * 3600, mode)
    serveur.terminate()
