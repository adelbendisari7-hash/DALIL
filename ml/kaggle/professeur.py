"""« Professeur » (25/12/2026) : un grand modèle ouvert lit chaque discussion entière et dit quelle pièce était en cause.

S'exécute sur Kaggle (2 GPU T4) dans les carnets 07_* (make_notebooks.py recopie ce fichier dans une cellule) ; entrée :
jeu privé « dalil-discussions » (a_lire.jsonl, pieces.json) ; sortie : /kaggle/working/etiquettes_<JUGE>_<LOT>.jsonl.
Le modèle tourne avec llama.cpp (binaire officiel CUDA) : la version 4 bits tient sur les deux cartes. Les consignes et la
liste des pièces, communes à toutes les questions, ne sont calculées qu'une fois par « place » du serveur (id_slot).
Aucun texte n'est écrit dans la sortie, sauf la courte preuve recopiée (relue sur le PC, hors git).
"""
import json
import os
import subprocess
import threading
import time
import urllib.request

JUGES = {   # nom -> (dépôt, fichiers à prendre, premier fichier, options du serveur)
    "qwen4": ("unsloth/Qwen4-35B-A3B-GGUF", ["UD-Q4_K_S/*"], "UD-Q4_K_S/Qwen4-35B-A3B-UD-Q4_K_S-00001-of-00002.gguf", []),
    "gemma4": ("unsloth/gemma-4-26B-A4B-it-qat-GGUF", ["gemma-4-26B-A4B-it-qat-UD-Q4_K_XL.gguf"],
               "gemma-4-26B-A4B-it-qat-UD-Q4_K_XL.gguf", []),
}
VERSION_LLAMA = "b13707"
PORT = 8080

CONSIGNES = """Tu es un mécanicien automobile très expérimenté. On te donne une discussion de forum : la question d'un conducteur, des réponses, puis parfois le retour de l'AUTEUR de la question. Ton travail : dire quelle PIÈCE était réellement en cause. Le texte peut être en anglais (VEHICLE, ANSWER), ou une plainte où le conducteur raconte aussi la réparation : réponds quand même en français.

Réponds par un objet JSON avec ces champs, dans cet ordre :
- "preuve" : le plus court extrait de la discussion (15 mots au plus, recopié tel quel) qui montre la cause ; "" s'il n'y en a pas.
- "etat" :
  "confirmee" = l'AUTEUR dit que réparer ou remplacer cette pièce a réglé la panne, ou qu'un contrôle ou un garage a établi que c'était elle ;
  "probable" = rien n'est confirmé, mais la discussion ou les symptômes désignent nettement une pièce ;
  "inconnue" = impossible de trancher ;
  "hors_sujet" = la question ne décrit pas une panne (achat, avis, référence, mode d'emploi, simple entretien).
- "piece" : le code de la pièce en cause, pris dans la liste ; "autre" si la pièce n'est pas dans la liste ; "aucune" si etat vaut "inconnue" ou "hors_sujet".
- "autre" : si piece vaut "autre", le nom de la pièce en 1 à 4 mots ; sinon "".
- "possibles" : 0 à 3 autres codes de la liste qu'un bon mécanicien vérifierait aussi d'après la seule question, du plus au moins probable.
- "symptomes" : si etat vaut "confirmee" ou "probable", ce que le conducteur voit, entend ou ressent, en une ou deux phrases courtes en français courant, comme il le dirait à un garagiste ("Ma voiture …") ; garde les voyants, les codes défaut et les circonstances (à froid, en freinant, en côte) ; ne nomme JAMAIS la pièce en cause, ni la cause, ni ce qui a été changé ou conseillé. Sinon "".

Règles :
- Une pièce changée sans effet n'est pas la cause. Une hypothèse (« je pense que », « ça doit être ») n'est pas une confirmation.
- Si l'auteur a changé plusieurs pièces à la fois, prends celle qui explique le mieux les symptômes, avec "probable".
- Fil coupé, faux contact, oxydation, faisceau, masse, prise mal enclenchée, cosse, relais ou fusible en cause : "fusibles-cosses", même si la prise est celle d'un capteur, d'un compteur ou d'un calculateur.
- Capteur PMH ou de régime : "capteur-vilebrequin". Pompe à injection, haute pression ou de gavage : "pompe-carburant". Moteur pas à pas ou vanne de ralenti : "papillon-motorise". Butée, disque ou mécanisme d'embrayage : "kit-embrayage". Durite percée du liquide de refroidissement : "durite-refroidissement". Prise d'air ou durite de gazole : "durite-carburant". Wastegate, géométrie variable ou électrovanne de turbo : "turbocompresseur". Relais ou boîtier des bougies de préchauffage : "boitier-prechauffage". Joint ou retour d'injecteur : "injecteurs". Actuateur, électrovanne ou stop électrique de la pompe à injection : "pompe-carburant". Poulie, régulateur ou charbons d'alternateur : "alternateur". Chaîne, pignon ou tendeur de distribution : "kit-distribution". Convertisseur, électrovanne ou huile de boîte : "boite-vitesses". Bougies d'un moteur diesel : "bougies-prechauffage".
- Calculateur, commodo, contacteur de frein, pulseur ou résistance de ventilation, neiman, antidémarrage, clé, lève-vitre, serrure, compteur, jauge, essuie-glace, soupapes, arbre à cames, carburateur, durite de turbo ou d'air : "autre", avec le nom.

Liste des pièces (code = nom) :
"""


def lire_pieces(chemin):
    return json.load(open(chemin, encoding="utf-8"))


def consignes(pieces, preuve=True):
    t = CONSIGNES
    if not preuve:
        lignes = t.split("\n")
        t = "\n".join(x for x in lignes if not x.startswith('- "preuve"'))
    return t + "\n".join(f"{p['slug']} = {p['nom']}" for p in pieces)


def schema(pieces, preuve=True):
    codes = [p["slug"] for p in pieces]
    champs = {"etat": {"enum": ["confirmee", "probable", "inconnue", "hors_sujet"]},
              "piece": {"enum": codes + ["autre", "aucune"]},
              "autre": {"type": "string", "maxLength": 40},
              "possibles": {"type": "array", "items": {"enum": codes}, "maxItems": 3},
              "symptomes": {"type": "string", "maxLength": 300}}
    if preuve:
        champs = {"preuve": {"type": "string", "maxLength": 140}, **champs}
    return {"type": "object", "properties": champs, "required": list(champs), "additionalProperties": False}


def poster(chemin, corps, delai=600):
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}{chemin}", json.dumps(corps).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=delai) as r:
        return json.loads(r.read())


def sh(cmd):
    print("$", cmd[:200], flush=True)
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    print((r.stdout + r.stderr)[-1500:], flush=True)
    return r.returncode == 0


def installer_llama(dest="/tmp/llama"):
    """Binaire officiel ; s'il ne démarre pas sur cette machine, compilation pour la T4 seulement."""
    os.makedirs(dest, exist_ok=True)
    base = f"https://github.com/ggml-org/llama.cpp/releases/download/{VERSION_LLAMA}"
    for nom in (f"llama-{VERSION_LLAMA}-bin-ubuntu-cuda-12.8-x64.tar.gz", f"cudart-llama-{VERSION_LLAMA}-bin-ubuntu-cuda-12.8-x64.tar.gz"):
        sh(f"curl -sL -m 900 {base}/{nom} | tar xz -C {dest}")
    trouve = subprocess.run(f"find {dest} -name llama-server -type f", shell=True, capture_output=True, text=True).stdout.split()
    if trouve:
        dossier = os.path.dirname(trouve[0])
        libs = subprocess.run(f"find {dest} -name '*.so*' -printf '%h\\n' | sort -u", shell=True, capture_output=True, text=True)
        os.environ["LD_LIBRARY_PATH"] = ":".join(libs.stdout.split() + [os.environ.get("LD_LIBRARY_PATH", "")])
        r = subprocess.run([trouve[0], "--list-devices"], capture_output=True, text=True)
        print(r.stdout[-800:], r.stderr[-800:], flush=True)
        if r.returncode == 0 and "CUDA0" in r.stdout + r.stderr:
            return f"{dossier}/llama-server"
    print("binaire officiel inutilisable ici : compilation", flush=True)
    sh(f"rm -rf /tmp/src && git clone -q --depth 1 --branch {VERSION_LLAMA} https://github.com/ggml-org/llama.cpp /tmp/src")
    sh("cmake /tmp/src -B /tmp/src/build -DBUILD_SHARED_LIBS=OFF -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=75 "
       "-DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF")
    if not sh("cmake --build /tmp/src/build --config Release -j 4 --target llama-server"):
        raise SystemExit("llama.cpp ne se compile pas")
    return "/tmp/src/build/bin/llama-server"


def lancer_serveur(binaire, modele, places, options, contexte=4096):
    cmd = [binaire, "--model", modele, "--port", str(PORT), "-c", str(places * contexte), "-np", str(places),
           "-b", "4096", "-ub", "1024", "--fit-target", "512", "--reasoning", "off", "--no-webui", *options]
    print(" ".join(cmd), flush=True)
    journal = open("/kaggle/working/serveur.log", "w")
    p = subprocess.Popen(cmd, stdout=journal, stderr=subprocess.STDOUT)
    for _ in range(900):
        if p.poll() is not None:
            break
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=5) as r:
                if r.status == 200:
                    sh("nvidia-smi --query-gpu=name,memory.used,memory.total --format=csv; free -g | head -2")
                    return p
        except OSError:
            pass
        time.sleep(1)
    print(open("/kaggle/working/serveur.log").read()[-6000:], flush=True)
    raise SystemExit("le serveur n'a pas démarré")


class Professeur:
    def __init__(self, pieces, places, preuve=True):
        self.schema, self.places = schema(pieces, preuve), places
        marque = "@@DISCUSSION@@"
        msgs = [{"role": "system", "content": consignes(pieces, preuve)}, {"role": "user", "content": marque}]
        gabarit = poster("/apply-template", {"messages": msgs, "chat_template_kwargs": {"enable_thinking": False}})["prompt"]
        self.avant, self.apres = gabarit.split(marque)
        print("fin du gabarit :", repr(self.avant[-60:]), repr(self.apres), flush=True)
        for k in range(places):   # consignes calculées une fois par place, gardées comme point de reprise
            poster("/completion", {"prompt": self.avant, "id_slot": k, "n_predict": 0, "cache_prompt": True})

    def lire(self, texte, place):
        r = poster("/completion", {"prompt": self.avant + texte + self.apres, "id_slot": place, "n_predict": 330,
                                   "temperature": 0, "cache_prompt": True, "json_schema": self.schema})
        t = r.get("timings", {})
        try:
            rep = json.loads(r["content"])
        except ValueError:
            rep = {"etat": "illisible"}
        return rep, (t.get("cache_n", r.get("tokens_cached", 0)), t.get("prompt_n", 0), t.get("predicted_n", 0))


def passer(prof, lignes, sortie, fin, etiquette=""):
    """Lit `lignes` avec une tâche par place ; s'arrête proprement à l'heure `fin` ; écrit au fil de l'eau."""
    verrou, it, bilan = threading.Lock(), iter(lignes), {"n": 0, "cache": 0, "lus": 0, "ecrits": 0, "erreurs": 0}
    debut, temoin = time.time(), []
    f = open(sortie, "a", encoding="utf-8")

    def tache(place):
        while time.time() < fin:
            with verrou:
                r = next(it, None)
            if r is None:
                return
            try:
                rep, (c, p, g) = prof.lire(r["t"], place)
            except Exception as e:  # une requête perdue n'arrête pas la nuit
                with verrou:
                    bilan["erreurs"] += 1
                    if bilan["erreurs"] <= 5:
                        print("erreur", r["n"], repr(e)[:200], flush=True)
                    trop = bilan["erreurs"] > 200
                if trop:
                    return
                time.sleep(2)
                continue
            with verrou:
                f.write(json.dumps({"n": r["n"], **rep}, ensure_ascii=False) + "\n")
                if r["n"] < 300 and rep.get("etat"):   # cas du corrigé : justesse mesurable depuis le journal, sans texte
                    temoin.append(f"{r['n']}:{rep['etat'][:4]}:{rep.get('piece')}")
                    if len(temoin) % 50 == 0:
                        print("TÉMOIN", " ".join(temoin[-50:]), flush=True)
                bilan["n"] += 1
                bilan["cache"] += c
                bilan["lus"] += p
                bilan["ecrits"] += g
                if bilan["n"] in (20, 100, 300) or bilan["n"] % 1000 == 0:
                    f.flush()
                    d = time.time() - debut
                    print(f"{etiquette} {bilan['n']} lues en {d / 60:.1f} min ({bilan['n'] / d:.2f}/s) ; "
                          f"par discussion : {bilan['cache'] / bilan['n']:.0f} jetons repris, {bilan['lus'] / bilan['n']:.0f} "
                          f"calculés, {bilan['ecrits'] / bilan['n']:.0f} écrits ; erreurs {bilan['erreurs']}", flush=True)

    fils = [threading.Thread(target=tache, args=(k,)) for k in range(prof.places)]
    [t.start() for t in fils]
    [t.join() for t in fils]
    f.close()
    d = time.time() - debut
    print(f"FIN {etiquette} : {bilan} en {d / 60:.1f} min, {bilan['n'] / max(d, 1):.2f}/s", flush=True)
    return bilan


def charger_lignes(plan=None):
    """plan = [(fichier, premier, dernier)] : ordre de lecture ; par défaut, toutes les discussions françaises."""
    entree = next(r for r, _, f in os.walk("/kaggle/input") if "a_lire.jsonl" in f)
    fichiers, lignes = {}, []
    for nom, premier, dernier in plan or [("a_lire.jsonl", 0, None)]:
        if nom not in fichiers:
            fichiers[nom] = [json.loads(x) for x in open(f"{entree}/{nom}", encoding="utf-8")]
        lignes += fichiers[nom][premier:dernier]
    return lire_pieces(f"{entree}/pieces.json"), lignes


def main(juge, essais, lot=None, heures=11.2, travail="/kaggle/working", plan=None):
    """essais = [(nom, places, preuve, premier, dernier)] : une passe par essai ; lot = (rang, nombre) : une ligne sur
    `nombre` (deux carnets se partagent la lecture sans se gêner)."""
    t0 = time.time()
    pieces, lignes = charger_lignes(plan)
    print(len(lignes), "discussions,", len(pieces), "pièces", flush=True)
    sh("nvidia-smi; df -h /tmp /kaggle/working; nproc; free -g | head -2")
    depot, motifs, fichier, options = JUGES[juge]
    from huggingface_hub import snapshot_download
    dossier = snapshot_download(depot, allow_patterns=motifs, local_dir="/tmp/modele", max_workers=8)
    print(f"modèle téléchargé en {(time.time() - t0) / 60:.1f} min", flush=True)
    binaire = installer_llama()
    for nom, places, preuve, premier, dernier in essais:
        serveur = lancer_serveur(binaire, f"{dossier}/{fichier}", places, options)
        choix = lignes[premier:dernier]
        if lot:
            choix = [r for r in choix if r["n"] % lot[1] == lot[0]]
        prof = Professeur(pieces, places, preuve)
        print(json.dumps(prof.lire(choix[0]["t"], 0), ensure_ascii=False)[:600], flush=True)
        passer(prof, choix, f"{travail}/etiquettes_{juge}_{nom}.jsonl", t0 + heures * 3600, f"{juge} {nom}")
        serveur.terminate()
        serveur.wait()
        sh(f"tail -c 1500 {travail}/serveur.log")
