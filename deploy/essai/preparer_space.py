"""Hébergement d'essai (01/12/2026) : envoie les modèles dans un dépôt Hugging Face PRIVÉ et l'API dans un Space Docker.

    backend\\.venv\\Scripts\\python deploy\\essai\\preparer_space.py            # tout
    backend\\.venv\\Scripts\\python deploy\\essai\\preparer_space.py --sans-modeles   # le code seulement (modèles déjà envoyés)

Prérequis (deploy/essai/LISEZMOI.md) : `hf auth login` avec un jeton en écriture ; deploy/essai/.env.essai rempli
(adresse de la base Supabase). Les secrets de l'API (clé des jetons, clé partagée avec le site) sont tirés au hasard
et gardés dans deploy/essai/.secrets.env (hors git) ; la clé partagée sert aussi à Vercel.
Rejouable : les dépôts existants sont réutilisés, les fichiers inchangés ne sont pas renvoyés.
"""
from __future__ import annotations

import argparse
import secrets
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SPACE_DIR = HERE / "_space"          # assemblé ici, hors git
MODEL_FILES = ["famille_rerank_a0.25.joblib", "qwen3-embedding-0.6b/*", "bge-reranker-v2-m3/*", "vectors/*"]
SKIP = shutil.ignore_patterns(".venv", "__pycache__", ".pytest_cache", "tests", "*.db", "*.db-journal", "e2e-media",
                              ".env", ".env.*")


def read_env(path: Path) -> dict[str, str]:
    out = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip()
    return out


def database_url(conf: dict[str, str]) -> str:
    """Adresse de la base avec le mot de passe encodé : un « @ », « : », « / », « # » ou « ? » dans le mot de passe
    casserait sinon la lecture de l'adresse. Une adresse déjà encodée (« %40 »...) n'est pas encodée deux fois."""
    from urllib.parse import quote, unquote
    url = conf.get("DALIL_DATABASE_URL", "").strip()
    if "://" not in url or "@" not in url:
        return url
    scheme, rest = url.split("://", 1)
    creds, hostpart = rest.rsplit("@", 1)          # l'hôte ne contient jamais « @ » ; le mot de passe peut
    if ":" not in creds:
        return url
    user, password = creds.split(":", 1)           # le nom d'utilisateur ne contient jamais « : »
    return f"{scheme}://{user}:{quote(unquote(password), safe='')}@{hostpart}"


def secrets_file() -> dict[str, str]:
    path = HERE / ".secrets.env"
    env = read_env(path)
    changed = False
    for key in ("DALIL_JWT_SECRET", "DALIL_PROXY_SECRET", "DALIL_TOTP_KEY"):   # clé TOTP : sécurité, 04/12/2026
        if not env.get(key):
            env[key] = secrets.token_urlsafe(48)
            changed = True
    if changed:
        path.write_text("# Secrets de l'hébergement d'essai, tirés au hasard (jamais dans git)\n"
                        + "".join(f"{k}={v}\n" for k, v in env.items()), encoding="utf-8")
    return env


def assemble() -> Path:
    if SPACE_DIR.exists():
        shutil.rmtree(SPACE_DIR)
    shutil.copytree(ROOT / "backend", SPACE_DIR / "backend", ignore=SKIP)
    shutil.copytree(ROOT / "data" / "seed", SPACE_DIR / "data" / "seed", ignore=SKIP)
    shutil.copy(HERE / "Dockerfile.space", SPACE_DIR / "Dockerfile")
    shutil.copy(HERE / "README.space.md", SPACE_DIR / "README.md")
    return SPACE_DIR


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--space", default="adelbendisari/dalil-api")
    ap.add_argument("--modeles", default="adelbendisari/dalil-modeles")
    ap.add_argument("--sans-modeles", action="store_true")
    args = ap.parse_args()

    from huggingface_hub import HfApi
    api = HfApi()
    who = api.whoami()["name"]
    conf = read_env(HERE / ".env.essai")
    db_url = database_url(conf)
    if not db_url.startswith("postgresql"):
        raise SystemExit("deploy/essai/.env.essai : DALIL_DATABASE_URL (adresse Supabase en postgresql+psycopg2://...) manquante")
    sec = secrets_file()
    print(f"compte Hugging Face : {who}")

    if not args.sans_modeles:
        api.create_repo(args.modeles, repo_type="model", private=True, exist_ok=True)
        if not api.model_info(args.modeles).private:
            raise SystemExit(f"{args.modeles} n'est pas privé : arrêt (le classifieur ne doit jamais être public)")
        print(f"envoi des modèles vers {args.modeles} (privé, ~2,3 Go)...")
        api.upload_folder(repo_id=args.modeles, repo_type="model", folder_path=str(ROOT / "ml" / "artifacts"),
                          allow_patterns=MODEL_FILES, commit_message="Modèles de production de DALIL")

    api.create_repo(args.space, repo_type="space", space_sdk="docker", private=False, exist_ok=True)
    read_token = conf.get("HF_READ_TOKEN") or api.token
    for key, value in {"DALIL_DATABASE_URL": db_url, "DALIL_JWT_SECRET": sec["DALIL_JWT_SECRET"],
                       "DALIL_PROXY_SECRET": sec["DALIL_PROXY_SECRET"], "DALIL_TOTP_KEY": sec["DALIL_TOTP_KEY"],
                       "HF_TOKEN": read_token}.items():
        api.add_space_secret(args.space, key, value)
    if conf.get("DALIL_ADMIN_PHONES"):
        api.add_space_secret(args.space, "DALIL_ADMIN_PHONES", conf["DALIL_ADMIN_PHONES"])
    api.add_space_variable(args.space, "DALIL_MODELS_REPO", args.modeles)
    # Version des modèles figée (identifiant du dernier envoi) : un dépôt modifié ou compromis ne change pas en
    # silence les modèles chargés par l'API (app/fetch_models.py, chaîne d'approvisionnement)
    revision = api.model_info(args.modeles).sha
    api.add_space_variable(args.space, "DALIL_MODELS_REVISION", revision)
    print(f"modèles figés à la version {revision[:12]}")
    folder = assemble()
    print(f"envoi du code vers le Space {args.space}...")
    api.upload_folder(repo_id=args.space, repo_type="space", folder_path=str(folder),
                      commit_message="API de DALIL (hébergement d'essai)", delete_patterns=["backend/**", "data/**"])
    owner, name = args.space.split("/")
    print(f"Space : https://huggingface.co/spaces/{args.space}")
    print(f"Adresse de l'API (pour Vercel) : https://{owner}-{name}.hf.space".replace("_", "-").lower())


if __name__ == "__main__":
    main()
