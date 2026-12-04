"""Télécharge les modèles de production depuis un dépôt Hugging Face privé (hébergement d'essai, 01/12/2026).

    DALIL_MODELS_REPO=adelbendisari/dalil-modeles HF_TOKEN=... python -m app.fetch_models

Le classifieur en service a un vocabulaire tiré de L'Argus et de Techniconnexion : il ne doit jamais être public.
Le Space (code public) le télécharge au démarrage avec un jeton gardé en secret. Sans DALIL_MODELS_REPO : rien à faire.
Rejouable : les fichiers déjà présents et identiques ne sont pas retéléchargés.
"""
from __future__ import annotations

import os
from pathlib import Path

from .config import REPO_ROOT

FILES = ["famille_rerank_a0.25.joblib", "qwen3-embedding-0.6b/*", "bge-reranker-v2-m3/*", "vectors/*"]


def main() -> None:
    repo = os.environ.get("DALIL_MODELS_REPO", "").strip()
    if not repo:
        print("DALIL_MODELS_REPO absent : modèles non téléchargés")
        return
    from huggingface_hub import snapshot_download
    target = REPO_ROOT / "ml" / "artifacts"
    target.mkdir(parents=True, exist_ok=True)
    # Version figée (DALIL_MODELS_REVISION : identifiant de commit du dépôt) : un dépôt modifié ou compromis ne change
    # pas en silence les modèles chargés par l'API (chaîne d'approvisionnement). Vide = dernière version, signalée.
    revision = os.environ.get("DALIL_MODELS_REVISION", "").strip() or None
    if revision is None:
        print("ATTENTION : DALIL_MODELS_REVISION absent, dernière version du dépôt téléchargée (à figer en production)")
    snapshot_download(repo_id=repo, repo_type="model", token=os.environ.get("HF_TOKEN") or None,
                      local_dir=str(target), allow_patterns=FILES, revision=revision)
    print(f"modèles prêts dans {target} : " + ", ".join(sorted(p.name for p in Path(target).iterdir())))


if __name__ == "__main__":
    main()
