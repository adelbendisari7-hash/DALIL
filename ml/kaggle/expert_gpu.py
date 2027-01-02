# « Expert » sur GPU (02/01/2027) : même épreuve qu'expert_tpu.py, avec Gemma 4 et llama.cpp, quand aucune machine TPU n'est libre.
# Suite de professeur.py (serveur) et expert_tpu.py (consignes). Entrée : jeu privé « dalil-expert » ; sortie : expert_gemma4_<mode>.jsonl.

# Défauts vus sur les 300 premières phrases : tournures marocaines, phrases laissées en lettres latines, mots inventés.
DARIJA_EN_PLUS = """

Pour bien faire :
- "arabe" : tout en lettres arabes, même les mots français gardés (batterie = باتري, embrayage = لومبرياج, démarrer = تديماري, frein = فران, voyant = لامبة). Seuls les codes défaut (P0300) et les noms de modèles restent en lettres latines.
- Algérien, pas marocain : « تاع » et jamais « ديال », « راهي / راهو », « بزاف », « كي », « ما ... ش ».
- Si tu n'es pas sûr d'un mot en darija, garde le mot français que tout le monde emploie au garage.
- Varie les phrases : parfois courte et sans détour, comme un SMS, parfois un peu plus longue."""


class ExpertGPU(Professeur):
    def __init__(self, pieces, places, darija=False):
        self.places, self.darija = places, darija
        codes = [p["slug"] for p in pieces]
        if darija:
            texte = {"type": "string", "maxLength": 600}
            self.schema = {"type": "object", "properties": {k: texte for k in ("arabe", "latin", "standard")},
                           "required": ["arabe", "latin", "standard"], "additionalProperties": False}
            consigne = CONSIGNES_DARIJA + DARIJA_EN_PLUS
        else:
            une = {"type": "object", "properties": {"code": {"enum": codes}, "p": {"type": "integer"}}, "required": ["code", "p"],
                   "additionalProperties": False}
            self.schema = {"type": "object", "properties": {"pieces": {"type": "array", "items": une, "minItems": 5, "maxItems": 5}},
                           "required": ["pieces"], "additionalProperties": False}
            consigne = CONSIGNES_EXPERT.replace('[["code", probabilité de 0 à 100], ...]', '[{"code": "…", "p": probabilité de 0 à 100}, ...]')
            assert '{"code"' in consigne
            consigne += "\n".join(f"{p['slug']} = {p['nom']}" for p in pieces)
        marque = "@@QUESTION@@"
        msgs = [{"role": "system", "content": consigne}, {"role": "user", "content": marque}]
        gabarit = poster("/apply-template", {"messages": msgs, "chat_template_kwargs": {"enable_thinking": False}})["prompt"]
        self.avant, self.apres = gabarit.split(marque)
        for k in range(places):
            poster("/completion", {"prompt": self.avant, "id_slot": k, "n_predict": 0, "cache_prompt": True})

    def lire(self, texte, place):
        r = poster("/completion", {"prompt": self.avant + texte + self.apres, "id_slot": place, "n_predict": 700 if self.darija else 220,
                                   "temperature": 0.6 if self.darija else 0, "cache_prompt": True, "json_schema": self.schema})
        t = r.get("timings", {})
        try:
            rep = json.loads(r["content"])
            if not self.darija:
                vus = {}
                for x in rep["pieces"]:
                    vus.setdefault(x["code"], x["p"])
                rep = {"pieces": list(vus.items())}
        except (ValueError, KeyError, TypeError):
            rep = {"illisible": r.get("content", "")[-120:]}
        return rep, (t.get("cache_n", 0), t.get("prompt_n", 0), t.get("predicted_n", 0))


def main_expert_gpu(modes, juge="gemma4", places=12, contexte=7168, heures=6.0, lot=None, travail="/kaggle/working"):
    t0 = time.time()
    entree = next(r for r, _, f in os.walk("/kaggle/input") if "taches.jsonl" in f)
    taches = [json.loads(x) for x in open(f"{entree}/taches.jsonl", encoding="utf-8") if x.strip()]
    pieces = lire_pieces(f"{entree}/pieces.json")
    sh("nvidia-smi; free -g | head -2")
    depot, motifs, fichier, options = JUGES[juge]
    from huggingface_hub import snapshot_download
    dossier = snapshot_download(depot, allow_patterns=motifs, local_dir="/tmp/modele", max_workers=8)
    serveur = lancer_serveur(installer_llama(), f"{dossier}/{fichier}", places, options, contexte)
    for mode in modes:
        choix = [t for t in taches if t["mode"] == mode and (lot is None or t["n"] % lot[1] == lot[0])]
        print(mode, len(choix), flush=True)
        passer(ExpertGPU(pieces, places, mode.startswith("darija")), choix, f"{travail}/expert_{juge}_{mode}.jsonl", t0 + heures * 3600, mode)
    serveur.terminate()
