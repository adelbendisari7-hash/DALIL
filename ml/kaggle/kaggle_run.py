"""Pilote Kaggle de l'étape 7 : envoie les données, lance les carnets sur GPU, suit et rapatrie les résultats.

    ml/kaggle/.venv/Scripts/python ml/kaggle/kaggle_run.py whoami
    ml/kaggle/.venv/Scripts/python ml/kaggle/kaggle_run.py dataset              # crée ou met à jour « dalil-pipeline » (privé)
    ml/kaggle/.venv/Scripts/python ml/kaggle/kaggle_run.py push 01_traduction   # lance un carnet sur GPU T4
    ml/kaggle/.venv/Scripts/python ml/kaggle/kaggle_run.py status 01_traduction
    ml/kaggle/.venv/Scripts/python ml/kaggle/kaggle_run.py output 01_traduction # télécharge les sorties utiles
    ml/kaggle/.venv/Scripts/python ml/kaggle/kaggle_run.py adapter              # envoie ml/artifacts/lora_adapter (carnet 04)

Identifiants : clé API Kaggle (Settings > API) dans %USERPROFILE%\\.kaggle\\kaggle.json ou variable KAGGLE_API_TOKEN.
Tout est privé : le jeu de données et les carnets ne sont visibles que par le titulaire du compte.
"""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
# Dossier de préparation hors de OneDrive : la synchronisation verrouille les fichiers en cours de copie.
STAGING = Path(os.environ.get("LOCALAPPDATA", tempfile.gettempdir())) / "dalil-kaggle" / "staging"
KERNELS = HERE / "_kernels"
OUTPUTS = HERE / "_outputs"
# « python -m kaggle » plutôt que le lanceur kaggle.exe : celui-ci garde le chemin absolu du dossier au moment
# de l'installation et ne répond plus (sans message) si le projet est déplacé.
KAGGLE = [sys.executable, "-m", "kaggle"]
DATASET_SLUG = "dalil-pipeline"
CAMEMBERT_SLUG = "dalil-camembert"
SONS_SLUG = "dalil-sons"   # extraits de 5 s et manifeste (ml/audio/assembler_sons.py), privé
# Jeu réduit pour CamemBERT : jeux d'entraînement construits (ml/kaggle/build_camembert_sets.py), amorçage et jeux de
# test publics. Ni data/test_prive/, ni les messages complets des forums.
# Demande de l'utilisateur (27/11/2026, accord déclaré des deux forums) : aussi les données complètes anonymisées.
CAMEMBERT_INCLUDE = ["data/seed", "data/test", "data/processed/camembert", "data/processed/train",
                     "data/processed/largus_forum.jsonl", "data/processed/techniconnexion.jsonl"]
ADAPTER_SLUG = "dalil-lora-adapter"
ADAPTER_DIR = ROOT / "ml" / "artifacts" / "lora_adapter"
DISCUSSIONS_SLUG = "dalil-discussions"   # discussions anonymisées (ml/preparer_discussions.py), privé
ELEVE_SLUG = "dalil-eleve"               # jeu d'entraînement de l'élève (ml/preparer_eleve.py)
EXPERT_SLUG = "dalil-expert"         # questions seules, pour l'épreuve du grand modèle (privé)
ELEVE_DARIJA_SLUG = "dalil-eleve-darija"   # français, darija et arabe (ml/preparer_eleve_darija.py)
DARIJA_SLUG = "dalil-darija"         # phrases à réécrire en darija et en arabe (privé)
QUESTIONS_SLUG = "dalil-questions"   # discussions coupées avant la solution (privé)
NOTEBOOKS = {
    **{f"07_professeur_{x}": {"slug": f"dalil-07-professeur-{x.replace('_', '-')}", "outputs": ["etiquettes_*.jsonl"],
                              "base": DISCUSSIONS_SLUG} for x in ("essai_qwen4", "essai_gemma4", "a", "b", "c", "d", "e")},
    **{f"07_professeur_{x}": {"slug": f"dalil-07-professeur-{x.replace('_', '-')}", "outputs": ["etiquettes_*.jsonl", "vllm.log"],
                              "base": DISCUSSIONS_SLUG, "tpu": True} for x in ("essai_tpu", "tpu")},
    "08_eleve": {"slug": "dalil-08-eleve", "outputs": ["*.onnx", "*.json", "*.npz", "*.log"], "base": ELEVE_SLUG},
    "08_eleve_grands": {"slug": "dalil-08-eleve-grands", "outputs": ["*.onnx", "*.onnx.data", "*.safetensors", "*.json", "*.npz", "*.log"],
                        "base": ELEVE_SLUG},
    "08_eleve_darija": {"slug": "dalil-08-eleve-darija", "outputs": ["*.onnx", "*.safetensors", "*.json", "*.npz", "*.log"],
                        "base": ELEVE_DARIJA_SLUG},
    "09_questions_tpu": {"slug": "dalil-09-questions-tpu", "outputs": ["reponses_*.jsonl", "vllm.log"], "base": QUESTIONS_SLUG,
                         "tpu": True},
    **{f"11_darija_{x}": {"slug": f"dalil-11-darija-{x}", "outputs": ["expert_*.jsonl", "serveur.log"], "base": DARIJA_SLUG} for x in "ab"},
    "10_expert_gpu": {"slug": "dalil-10-expert-gpu", "outputs": ["expert_*.jsonl", "serveur.log"], "base": EXPERT_SLUG},
    "10_expert_tpu": {"slug": "dalil-10-expert-tpu", "outputs": ["expert_*.jsonl", "vllm.log"], "base": EXPERT_SLUG, "tpu": True},
    "01_traduction": {"slug": "dalil-01-traduction", "outputs": ["dalil_processed.zip"]},
    "02_encodeur_fr": {"slug": "dalil-02-encodeur-fr", "outputs": ["*_onnx.zip"]},
    "02_encodeur_enfr": {"slug": "dalil-02-encodeur-enfr", "outputs": ["*_onnx.zip"]},
    "02_encodeur_camembert": {"slug": "dalil-02-encodeur-camembert", "outputs": ["*_onnx.zip"]},
    # 27/11/2026 : jeu réduit « dalil-camembert » (kaggle_run.py dataset-camembert)
    "02_camembert_familles": {"slug": "dalil-02-camembert-familles", "outputs": ["*_onnx.zip"], "base": CAMEMBERT_SLUG},
    "02_camembert_pieces": {"slug": "dalil-02-camembert-pieces", "outputs": ["*_onnx.zip"], "base": CAMEMBERT_SLUG},
    "03_lora_llm": {"slug": "dalil-03-lora-llm", "outputs": ["*.gguf", "*-evaluation.json"]},
    "04_fusion_gguf": {"slug": "dalil-04-fusion-gguf", "outputs": ["*.gguf", "*-evaluation.json"],
                       "datasets": [ADAPTER_SLUG]},
    "06_sons": {"slug": "dalil-06-sons", "outputs": ["sons_onnx.zip", "sons-resultats.json"], "base": SONS_SLUG,
                "datasets": ["dalil-sons-manifeste"]},
    "06b_sons_A": {"slug": "dalil-06b-sons-a", "outputs": ["sons_tetes_A.json", "sons-resultats-A.json"],
                   "base": SONS_SLUG, "datasets": ["dalil-sons-manifeste"]},
    "05_vecteurs": {"slug": "dalil-05-vecteurs", "outputs": ["chunk_vectors.npy", "chunk_ids.json", "check_queries.json", "*.zip"]},
}
# Ce qui part sur Kaggle : le code et les données traitées, jamais les données brutes ni les environnements.
INCLUDE = ["backend", "data/pipeline", "data/seed", "data/test", "data/processed"]
IGNORE = shutil.ignore_patterns(".venv", "__pycache__", "*.db", "*.db-journal", ".pytest*", "tests", "*.tmp", "_staging")


def kaggle(*args: str, check: bool = True) -> str:
    res = subprocess.run([*KAGGLE, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (res.stdout or "") + (res.stderr or "")
    if check and res.returncode != 0:
        raise SystemExit(f"kaggle {' '.join(args)} a échoué :\n{out}")
    return out


def username() -> str:
    from kaggle.api.kaggle_api_extended import KaggleApi

    api = KaggleApi()
    api.authenticate()
    user = api.get_config_value("username") or getattr(api, "config_values", {}).get("username")
    if not user:
        raise SystemExit("nom d'utilisateur Kaggle introuvable : ajouter \"username\" dans kaggle.json")
    return user


def _force_remove(func, path, _exc):
    """Supprime aussi les fichiers en lecture seule (copiés depuis OneDrive)."""
    import stat

    os.chmod(path, stat.S_IWRITE)
    func(path)


def stage() -> Path:
    folder = STAGING
    if folder.exists():
        try:
            shutil.rmtree(folder, onexc=_force_remove)
        except OSError:  # dossier encore verrouillé : on en prend un neuf
            import time

            folder = STAGING.with_name(f"staging-{int(time.time())}")
    for rel in INCLUDE:
        src = ROOT / rel
        if src.exists():
            shutil.copytree(src, folder / rel, ignore=IGNORE)
    size = sum(p.stat().st_size for p in folder.rglob("*") if p.is_file()) / 1e6
    print(f"préparé : {folder} ({size:.0f} Mo)")
    return folder


def cmd_dataset() -> None:
    user = username()
    folder = stage()
    (folder / "dataset-metadata.json").write_text(json.dumps({
        "title": DATASET_SLUG, "id": f"{user}/{DATASET_SLUG}", "licenses": [{"name": "other"}],
        "subtitle": "Code et données traitées du projet DALIL (privé)",
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    exists = DATASET_SLUG in kaggle("datasets", "list", "--mine", "-s", DATASET_SLUG, check=False)
    if exists:
        print(kaggle("datasets", "version", "-p", str(folder), "-m", "mise à jour depuis le portable", "-r", "zip"))
    else:
        print(kaggle("datasets", "create", "-p", str(folder), "-r", "zip"))  # privé par défaut
    print(kaggle("datasets", "status", f"{user}/{DATASET_SLUG}", check=False))


def cmd_dataset_camembert() -> None:
    user = username()
    folder = STAGING.with_name("staging-camembert")
    if folder.exists():
        shutil.rmtree(folder, onexc=_force_remove)
    for rel in CAMEMBERT_INCLUDE:
        src = ROOT / rel
        if src.is_file():
            (folder / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, folder / rel)
        else:
            shutil.copytree(src, folder / rel, ignore=IGNORE)
    leaks = [p for p in folder.rglob("*") if "test_prive" in p.parts]   # jeux de test privés : jamais entraînés
    if leaks:
        raise SystemExit(f"fichiers à ne pas envoyer : {leaks}")
    (folder / "dataset-metadata.json").write_text(json.dumps({
        "title": CAMEMBERT_SLUG, "id": f"{user}/{CAMEMBERT_SLUG}", "licenses": [{"name": "other"}],
        "subtitle": "Jeux d'entraînement CamemBERT de DALIL (privé, forums anonymisés)",
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    size = sum(p.stat().st_size for p in folder.rglob("*") if p.is_file()) / 1e6
    print(f"préparé : {folder} ({size:.0f} Mo)")
    if CAMEMBERT_SLUG in kaggle("datasets", "list", "--mine", "-s", CAMEMBERT_SLUG, check=False):
        print(kaggle("datasets", "version", "-p", str(folder), "-m", "mise à jour depuis le portable", "-r", "zip"))
    else:
        print(kaggle("datasets", "create", "-p", str(folder), "-r", "zip"))  # privé par défaut
    print(kaggle("datasets", "status", f"{user}/{CAMEMBERT_SLUG}", check=False))


def cmd_dataset_sons() -> None:
    """Envoie data/processed/sons (extraits WAV + manifeste) comme jeu privé « dalil-sons »."""
    user = username()
    src = ROOT / "data" / "processed" / "sons"
    if not (src / "manifeste.csv").exists():
        raise SystemExit("lancer d'abord : python ml/audio/assembler_sons.py")
    folder = STAGING.with_name("staging-sons")
    if folder.exists():
        shutil.rmtree(folder, onexc=_force_remove)
    folder.mkdir(parents=True)
    import csv
    rows = list(csv.DictReader(open(src / "manifeste.csv", encoding="utf-8")))
    rows = [r for r in rows if r["source"] != "dcase_toycar" or r["split"] == "test"]   # le carnet n'utilise que ceux-là
    with open(folder / "manifeste.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (folder / "clips").mkdir()
    for r in rows:
        shutil.copy2(src / "clips" / f"{r['clip_id']}.wav", folder / "clips" / f"{r['clip_id']}.wav")
    print(f"{len(rows)} extraits préparés")
    (folder / "dataset-metadata.json").write_text(json.dumps({
        "title": SONS_SLUG, "id": f"{user}/{SONS_SLUG}", "licenses": [{"name": "other"}],
        "subtitle": "Sons de moteurs de DALIL (privé, usage interne)"}, ensure_ascii=False, indent=2), encoding="utf-8")
    if SONS_SLUG in kaggle("datasets", "list", "--mine", "-s", SONS_SLUG, check=False):
        print(kaggle("datasets", "version", "-p", str(folder), "-m", "mise à jour", "-r", "zip"))
    else:
        print(kaggle("datasets", "create", "-p", str(folder), "-r", "zip"))
    print(kaggle("datasets", "status", f"{user}/{SONS_SLUG}", check=False))


def cmd_dataset_discussions() -> None:
    """Envoie les discussions anonymisées (numéro neutre et texte) et la liste des pièces : jeu privé « dalil-discussions ».
    L'index (identifiants, corrigés, cas de contrôle) reste sur le PC."""
    user = username()
    folder = STAGING.with_name("staging-discussions")
    if folder.exists():
        shutil.rmtree(folder, onexc=_force_remove)
    folder.mkdir(parents=True)
    for nom in ("a_lire.jsonl", "a_lire_en.jsonl", "a_lire_plus.jsonl"):
        shutil.copy2(ROOT / "data" / "processed" / "discussions" / nom, folder / nom)
    familles = json.loads((ROOT / "data" / "seed" / "part_categories.json").read_text(encoding="utf-8"))["families"]
    pieces = [{"slug": c["slug"], "nom": c["name_fr"], "famille": f["slug"]} for f in familles for c in f["children"]]
    (folder / "pieces.json").write_text(json.dumps(pieces, ensure_ascii=False), encoding="utf-8")
    (folder / "dataset-metadata.json").write_text(json.dumps({
        "title": DISCUSSIONS_SLUG, "id": f"{user}/{DISCUSSIONS_SLUG}", "licenses": [{"name": "other"}],
        "subtitle": "Discussions de forums anonymisées de DALIL (privé)"}, ensure_ascii=False, indent=2), encoding="utf-8")
    print([(p.name, round(p.stat().st_size / 1e6, 1)) for p in folder.iterdir()])
    if DISCUSSIONS_SLUG in kaggle("datasets", "list", "--mine", "-s", DISCUSSIONS_SLUG, check=False):
        print(kaggle("datasets", "version", "-p", str(folder), "-m", "mise à jour", "-r", "zip"))
    else:
        print(kaggle("datasets", "create", "-p", str(folder), "-r", "zip"))   # privé par défaut
    print(kaggle("datasets", "status", f"{user}/{DISCUSSIONS_SLUG}", check=False))


def cmd_dataset_eleve(slug: str = ELEVE_SLUG, dossier: str = "eleve") -> None:
    """Envoie le jeu d'entraînement de l'élève (ml/preparer_eleve.py), ou celui de l'élève multilingue
    (ml/preparer_eleve_darija.py) : jeux privés « dalil-eleve » et « dalil-eleve-darija »."""
    user, src = username(), ROOT / "data" / "processed" / dossier
    folder = STAGING.with_name(f"staging-{dossier.replace('_', '-')}")
    if folder.exists():
        shutil.rmtree(folder, onexc=_force_remove)
    folder.mkdir(parents=True)
    for nom in ("train.jsonl", "val.jsonl", *(["corpus.txt.gz"] if (src / "corpus.txt.gz").exists() else [])):
        shutil.copy2(src / nom, folder / nom)
    shutil.copy2(ROOT / "data" / "test" / "dev_fr_synthetique.jsonl", folder / "dev.jsonl")   # réglages, jamais appris
    familles = json.loads((ROOT / "data" / "seed" / "part_categories.json").read_text(encoding="utf-8"))["families"]
    (folder / "pieces.json").write_text(json.dumps([{"slug": c["slug"], "nom": c["name_fr"], "famille": f["slug"]}
                                                    for f in familles for c in f["children"]], ensure_ascii=False), encoding="utf-8")
    (folder / "dataset-metadata.json").write_text(json.dumps({
        "title": slug, "id": f"{user}/{slug}", "licenses": [{"name": "other"}],
        "subtitle": "Jeu d'entraînement de l'élève de DALIL (privé, forums anonymisés)"}, ensure_ascii=False, indent=2), encoding="utf-8")
    if slug in {x.split("/")[-1].split()[0] for x in kaggle("datasets", "list", "--mine", "-s", slug, check=False).splitlines() if "/" in x}:
        print(kaggle("datasets", "version", "-p", str(folder), "-m", "mise à jour", "-r", "zip"))
    else:
        print(kaggle("datasets", "create", "-p", str(folder), "-r", "zip"))   # privé par défaut
    print(kaggle("datasets", "status", f"{user}/{slug}", check=False))


def cmd_dataset_questions() -> None:
    """Envoie les discussions coupées avant la solution et la banque de questions : jeu privé « dalil-questions »."""
    user, src = username(), ROOT / "data" / "processed" / "questions"
    folder = STAGING.with_name("staging-questions")
    if folder.exists():
        shutil.rmtree(folder, onexc=_force_remove)
    folder.mkdir(parents=True)
    for nom in ("a_lire_q.jsonl", "banque.json"):   # l'index (pièce trouvée, identifiants) reste sur le PC
        shutil.copy2(src / nom, folder / nom)
    (folder / "dataset-metadata.json").write_text(json.dumps({
        "title": QUESTIONS_SLUG, "id": f"{user}/{QUESTIONS_SLUG}", "licenses": [{"name": "other"}],
        "subtitle": "Questions de précision de DALIL (privé, forums anonymisés)"}, ensure_ascii=False, indent=2), encoding="utf-8")
    if QUESTIONS_SLUG in kaggle("datasets", "list", "--mine", "-s", QUESTIONS_SLUG, check=False):
        print(kaggle("datasets", "version", "-p", str(folder), "-m", "mise à jour", "-r", "zip"))
    else:
        print(kaggle("datasets", "create", "-p", str(folder), "-r", "zip"))   # privé par défaut
    print(kaggle("datasets", "status", f"{user}/{QUESTIONS_SLUG}", check=False))


def cmd_dataset_expert(slug: str = EXPERT_SLUG, dossier: str = "expert") -> None:
    """Envoie les questions posées au grand modèle (ml/preparer_expert.py), ou les phrases à réécrire en darija
    (ml/preparer_darija.py) : jeux privés « dalil-expert » et « dalil-darija »."""
    user, src = username(), ROOT / "data" / "processed" / dossier
    folder = STAGING.with_name(f"staging-{dossier}")
    if folder.exists():
        shutil.rmtree(folder, onexc=_force_remove)
    folder.mkdir(parents=True)
    for nom in ("taches.jsonl", "pieces.json"):   # l'index (pièce trouvée) reste sur le PC
        shutil.copy2(src / nom, folder / nom)
    (folder / "dataset-metadata.json").write_text(json.dumps({
        "title": slug, "id": f"{user}/{slug}", "licenses": [{"name": "other"}],
        "subtitle": "Phrases pour le grand modèle de DALIL (privé, forums anonymisés)"}, ensure_ascii=False, indent=2), encoding="utf-8")
    if slug in kaggle("datasets", "list", "--mine", "-s", slug, check=False):
        print(kaggle("datasets", "version", "-p", str(folder), "-m", "mise à jour", "-r", "zip"))
    else:
        print(kaggle("datasets", "create", "-p", str(folder), "-r", "zip"))   # privé par défaut
    print(kaggle("datasets", "status", f"{user}/{slug}", check=False))


def cmd_adapter() -> None:
    """Envoie l'adaptateur LoRA entraîné par le carnet 03 (ml/artifacts/lora_adapter) comme jeu de données privé,
    pour que le carnet 04 fasse évaluation, fusion et GGUF sans réentraîner."""
    user = username()
    if not (ADAPTER_DIR / "adapter_config.json").exists():
        raise SystemExit(f"adaptateur absent : {ADAPTER_DIR}")
    folder = STAGING.with_name("staging-adapter")
    if folder.exists():
        shutil.rmtree(folder, onexc=_force_remove)
    shutil.copytree(ADAPTER_DIR, folder)
    (folder / "dataset-metadata.json").write_text(json.dumps({
        "title": ADAPTER_SLUG, "id": f"{user}/{ADAPTER_SLUG}", "licenses": [{"name": "other"}],
        "subtitle": "Adaptateur LoRA DALIL (Qwen3-4B-Instruct-2507)",
    }, indent=2), encoding="utf-8")
    if ADAPTER_SLUG in kaggle("datasets", "list", "--mine", "-s", ADAPTER_SLUG, check=False):
        print(kaggle("datasets", "version", "-p", str(folder), "-m", "nouvel adaptateur"))
    else:
        print(kaggle("datasets", "create", "-p", str(folder)))
    print(kaggle("datasets", "status", f"{user}/{ADAPTER_SLUG}", check=False))


def cmd_push(name: str) -> None:
    user = username()
    nb = NOTEBOOKS[name]
    folder = KERNELS / name
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(HERE / f"{name}.ipynb", folder / f"{name}.ipynb")
    (folder / "kernel-metadata.json").write_text(json.dumps({
        "id": f"{user}/{nb['slug']}", "title": nb["slug"], "code_file": f"{name}.ipynb",
        "language": "python", "kernel_type": "notebook", "is_private": True,
        "enable_gpu": not nb.get("tpu"), "enable_tpu": bool(nb.get("tpu")), "enable_internet": True,
        "dataset_sources": [f"{user}/{d}" for d in [nb.get("base", DATASET_SLUG), *nb.get("datasets", [])]],
        "competition_sources": [], "kernel_sources": [],
    }, indent=2), encoding="utf-8")
    # Pas de type de GPU imposé : imposer la T4 a laissé un carnet plus d'une heure en file d'attente,
    # alors que Kaggle démarre aussitôt sur le premier GPU libre. KAGGLE_ACCELERATOR pour en forcer un.
    accel = "TpuV5E8" if nb.get("tpu") else os.environ.get("KAGGLE_ACCELERATOR")
    print(kaggle("kernels", "push", "-p", str(folder), *(["--accelerator", accel] if accel else [])))
    print(f"suivi : https://www.kaggle.com/code/{user}/{nb['slug']}")


def cmd_status(name: str) -> None:
    print(kaggle("kernels", "status", f"{username()}/{NOTEBOOKS[name]['slug']}", check=False).strip())


def cmd_output(name: str) -> None:
    user = username()
    dest = OUTPUTS / name
    dest.mkdir(parents=True, exist_ok=True)
    for pattern in NOTEBOOKS[name]["outputs"]:
        print(kaggle("kernels", "output", f"{user}/{NOTEBOOKS[name]['slug']}", "-p", str(dest), "-o",
                     "--file-pattern", pattern.replace("*", ".*"), check=False))
    print(f"sorties dans {dest} :", [p.name for p in dest.iterdir()])


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "whoami":
        print(username())
    elif cmd == "stage":
        stage()
    elif cmd == "dataset":
        cmd_dataset()
    elif cmd == "dataset-camembert":
        cmd_dataset_camembert()
    elif cmd == "dataset-sons":
        cmd_dataset_sons()
    elif cmd == "dataset-discussions":
        cmd_dataset_discussions()
    elif cmd == "dataset-eleve-darija":
        cmd_dataset_eleve(ELEVE_DARIJA_SLUG, "eleve_darija")
    elif cmd == "dataset-eleve":
        cmd_dataset_eleve()
    elif cmd == "dataset-questions":
        cmd_dataset_questions()
    elif cmd == "dataset-darija":
        cmd_dataset_expert(DARIJA_SLUG, "darija")
    elif cmd == "dataset-expert":
        cmd_dataset_expert()
    elif cmd == "adapter":
        cmd_adapter()
    elif cmd in ("push", "status", "output"):
        if not args or args[0] not in NOTEBOOKS:
            raise SystemExit(f"carnet attendu parmi : {', '.join(NOTEBOOKS)}")
        {"push": cmd_push, "status": cmd_status, "output": cmd_output}[cmd](args[0])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
