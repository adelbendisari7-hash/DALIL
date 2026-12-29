# Relevé des réponses aux questions de précision (29/12/2026), suite de professeur.py et professeur_tpu.py (même serveur).
# Entrée : jeu privé « dalil-questions » (ml/preparer_questions.py) ; sortie : reponses_qwen38.jsonl, des numéros seulement.
CONSIGNES_QUESTIONS = """Tu lis le message d'un conducteur dont la voiture est en panne, puis parfois la suite de la discussion. Pour chaque question de la liste, dis quelle réponse LE CONDUCTEUR donne lui-même dans le texte.

Règles :
- Ne relève que ce que le conducteur ÉCRIT ou décrit clairement sur sa voiture. Si le texte ne le dit pas, ne mets pas la question dans ta réponse. La plupart des questions n'ont pas de réponse : c'est normal.
- Ne devine jamais une réponse à partir de la panne probable, d'une hypothèse, d'une pièce citée ou de ce qui serait logique.
- Les phrases « MÉCANICIEN DEMANDE » ne sont pas des faits : elles servent seulement à comprendre la réponse de l'AUTEUR qui suit.
- Si le conducteur décrit l'état actuel et un état passé, prends l'état pendant la panne.
- « debut » = la réponse est déjà dans le PREMIER MESSAGE (ou dans VÉHICULE) ; « suite » = elle n'apparaît que dans la SUITE.

Réponds seulement par un objet JSON : {"debut": {"numéro de question": numéro de réponse, ...}, "suite": {...}}. Exemple : {"debut": {"4": 2, "17": 1}, "suite": {"9": 1}}. Rien trouvé : {"debut": {}, "suite": {}}.

Questions et réponses possibles :
"""


def consignes_questions(banque):
    return CONSIGNES_QUESTIONS + "\n".join(
        f"{i}. {q['text']} " + " ; ".join(f"{k} = {o}" for k, o in enumerate(q["options"], 1)) for i, q in enumerate(banque, 1))


def verifier_reponses(t, banque):
    """Garde les paires valides, renvoyées par identifiant de question et rang d'option (0, 1, …) ; None si illisible."""
    m = re.search(r"\{.*\}", t.split("</think>")[-1], re.S)
    try:
        d = json.loads(m.group(0))
    except (AttributeError, ValueError):
        return None
    out = {"debut": {}, "suite": {}}
    for partie in out:
        for q, o in (d.get(partie) or {}).items() if isinstance(d.get(partie), dict) else ():
            try:
                i, k = int(str(q).lstrip("qQ")) - 1, int(o) - 1
            except (TypeError, ValueError):
                continue
            if 0 <= i < len(banque) and 0 <= k < len(banque[i]["options"]) and banque[i]["id"] not in out["debut"]:
                out[partie][banque[i]["id"]] = k
    return out


class LecteurReponses(ProfesseurTPU if "ProfesseurTPU" in globals() else object):
    def __init__(self, banque, places):
        self.banque, self.places, self.effort = banque, places, None
        self.consignes = consignes_questions(banque)

    def verifier(self, t):
        return verifier_reponses(t, self.banque) or {"illisible": t[:120]}


def main_questions(depot="Qwen/Qwen3.8-27B", heures=6.0, travail="/kaggle/working"):
    t0 = time.time()
    if not tpu_present():
        raise SystemExit("pas de TPU dans cette session")
    entree = next(r for r, _, f in os.walk("/kaggle/input") if "a_lire_q.jsonl" in f)
    lignes = [json.loads(x) for x in open(f"{entree}/a_lire_q.jsonl", encoding="utf-8") if x.strip()]
    banque = json.load(open(f"{entree}/banque.json", encoding="utf-8"))
    print(len(lignes), "discussions,", len(banque), "questions", flush=True)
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
    lecteur = LecteurReponses(banque, places + places // 4)
    for r in lignes[:5]:   # des numéros, aucun texte
        print(r["n"], json.dumps(lecteur.lire(r["t"])), flush=True)
    passer(lecteur, lignes, f"{travail}/reponses_qwen38.jsonl", t0 + heures * 3600, "questions")
    serveur.terminate()
