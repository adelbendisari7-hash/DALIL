# Variante TPU v5e-8 (25/12/2026) : Qwen3.8-27B complet (bf16) servi par vllm-tpu, dans la session seulement (aucune
# adresse publique : les discussions ne sortent pas du carnet privé). Suite de professeur.py (même cellule de départ).
# - cache de préfixe coupé : il mélange les réponses simultanées sur ce modèle (vllm-project/tpu-inference #4089) ;
# - pas de décodage spéculatif : il faussait les réponses (#3178) ; pas de grammaire : la réponse est vérifiée ici.
import re
import sys

PORT_TPU = 8000
VENV = "/tmp/venv"
ESSAIS_SERVEUR = [("0.35.0", 64, 4096), ("0.35.0", 24, 2048), ("0.28.0", 16, 2048)]   # (version, places, jetons par pas)


def tpu_present():
    code = "import jax; d = jax.devices(); print('TPU', len(d), d[0].platform)"
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=300)
    print(r.stdout[-300:], r.stderr[-500:], flush=True)
    return "TPU 8 tpu" in r.stdout


def installer_vllm(version):
    sh(f"rm -rf {VENV}; {sys.executable} -m pip install -q uv && {sys.executable} -m uv venv {VENV} --python {sys.executable} -q")
    return sh(f"{sys.executable} -m uv pip install -q --python {VENV}/bin/python --torch-backend=cpu vllm-tpu=={version}")


def lancer_vllm(modele, places, jetons, attente=3000):
    env = dict(os.environ, VLLM_XLA_CACHE_PATH="/tmp/xla_cache", MIN_TOKEN_BUCKET="64", NUM_PRECOMPILE_WORKERS="4")
    env.pop("TPU_LIBRARY_PATH", None)
    cmd = [f"{VENV}/bin/python", "-m", "vllm.entrypoints.openai.api_server", "--model", modele, "--host", "127.0.0.1",
           "--port", str(PORT_TPU), "--served-model-name", "professeur", "--tensor-parallel-size", "8",
           "--max-model-len", "6144", "--max-num-seqs", str(places), "--max-num-batched-tokens", str(jetons),
           "--no-enable-prefix-caching", "--limit-mm-per-prompt", json.dumps({"image": 0, "video": 0})]
    print(" ".join(cmd), flush=True)
    chemin = "/kaggle/working/vllm.log"
    p = subprocess.Popen(cmd, stdout=open(chemin, "w"), stderr=subprocess.STDOUT, env=env)
    t = time.time()
    while time.time() - t < attente and p.poll() is None:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT_TPU}/health", timeout=5) as r:
                if r.status == 200:
                    print(f"serveur prêt en {(time.time() - t) / 60:.1f} min", flush=True)
                    return p
        except OSError:
            pass
        time.sleep(5)
        if int(time.time() - t) % 120 < 5:
            derniere = [x for x in open(chemin, errors="replace").read().splitlines() if x.strip()][-1:]
            print(f"  {(time.time() - t) / 60:.0f} min :", (derniere or [""])[0][:200], flush=True)
    journal = open(chemin, errors="replace").read()
    erreurs = [x for x in journal.splitlines() if re.search(r"Error|RESOURCE|Exception", x)]
    print("ÉCHEC du serveur\n", "\n".join(erreurs[:12])[:3000], "\n…\n", journal[-2500:], flush=True)
    if p.poll() is None:
        p.kill()
        p.wait()
    return None


class ProfesseurTPU:
    """Même usage que Professeur. effort : None = sans réflexion ; « low »… = réflexion courte avant la réponse."""

    def __init__(self, pieces, places, effort=None):
        self.places, self.effort = places, effort
        self.codes = {p["slug"] for p in pieces}
        self.consignes = consignes(pieces) + "\n\nRéponds seulement par l'objet JSON, sans autre texte."

    def lire(self, texte, place=0):
        reglage = {"enable_thinking": False} if not self.effort else {"enable_thinking": True, "reasoning_effort": self.effort}
        corps = {"model": "professeur", "temperature": 0, "max_tokens": 380 if not self.effort else 2200,
                 "chat_template_kwargs": reglage,
                 "messages": [{"role": "system", "content": self.consignes}, {"role": "user", "content": texte}]}
        req = urllib.request.Request(f"http://127.0.0.1:{PORT_TPU}/v1/chat/completions", json.dumps(corps).encode(),
                                     {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=900) as r:
            rep = json.loads(r.read())
        u = rep["usage"]
        return self.verifier(rep["choices"][0]["message"].get("content") or ""), (0, u["prompt_tokens"], u["completion_tokens"])

    def verifier(self, t):
        t = t.split("</think>")[-1]
        m = re.search(r"\{.*\}", t, re.S)
        try:
            d = json.loads(m.group(0))
        except (AttributeError, ValueError):
            return {"etat": "illisible", "brut": t[:200]}
        if d.get("etat") not in ("confirmee", "probable", "inconnue", "hors_sujet"):
            return {"etat": "illisible", "brut": t[:200]}
        if d.get("piece") not in self.codes and d.get("piece") not in ("autre", "aucune"):
            d["autre"], d["piece"] = str(d.get("piece"))[:40], "autre"
        return {"preuve": str(d.get("preuve") or "")[:160], "etat": d["etat"], "piece": d["piece"],
                "autre": str(d.get("autre") or "")[:40],
                "possibles": [x for x in (d.get("possibles") or []) if x in self.codes][:3],
                "symptomes": str(d.get("symptomes") or "")[:320]}


def main_tpu(essais, depot="Qwen/Qwen3.8-27B", nom_juge="qwen38", heures=8.4, travail="/kaggle/working", plan=None):
    """essais = [(nom, effort, premier, dernier)]"""
    t0 = time.time()
    if not tpu_present():
        raise SystemExit("pas de TPU dans cette session")
    pieces, lignes = charger_lignes(plan)
    sh("df -h /tmp /kaggle/working /dev/shm; free -g | head -2; nproc")
    os.environ["HF_XET_HIGH_PERFORMANCE"] = "1"
    from huggingface_hub import snapshot_download
    modele = snapshot_download(depot, allow_patterns=["*.safetensors", "*.json", "*.txt", "*.jinja"], local_dir="/tmp/modele",
                               max_workers=16)
    print(f"modèle téléchargé en {(time.time() - t0) / 60:.1f} min", flush=True)
    serveur, installee = None, None
    for version, places, jetons in ESSAIS_SERVEUR:
        if version != installee:
            if not installer_vllm(version):
                continue
            installee = version
        serveur = lancer_vllm(modele, places, jetons)
        if serveur:
            break
    if not serveur:
        raise SystemExit("aucun réglage du serveur ne marche")
    for nom, effort, premier, dernier in essais:
        prof = ProfesseurTPU(pieces, places + places // 4, effort)   # un peu plus de demandes que de places : jamais à vide
        print(json.dumps(prof.lire(lignes[premier]["t"]), ensure_ascii=False)[:600], flush=True)
        passer(prof, lignes[premier:dernier], f"{travail}/etiquettes_{nom_juge}_{nom}.jsonl", t0 + heures * 3600,
               f"{nom_juge} {nom}")
    serveur.terminate()
