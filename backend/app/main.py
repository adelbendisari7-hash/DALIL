"""API DALIL — préfixe /api/v1, documentation OpenAPI sur /docs."""
import json
import logging
import threading
import time

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .routers import account, admin, auth, holds, public, push, shops, sound, team
from .services.translation import localize, wants_arabic

app = FastAPI(
    title="DALIL API",
    version="0.1.0",
    description="Diagnostic automobile assisté et localisation de pièces détachées à Oran.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in get_settings().cors_origins.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



@app.middleware("http")
async def arabic_content(request: Request, call_next):
    """Interface en arabe (en-tête X-Lang: ar) : les textes du serveur de chaque réponse JSON passent en arabe
    (services/translation.py). Le calcul reste en français ; seules les réponses changent."""
    response = await call_next(request)
    if not wants_arabic(request.headers.get("x-lang")) or "application/json" not in response.headers.get("content-type", ""):
        return response
    body = b"".join([chunk async for chunk in response.body_iterator])
    try:
        data = localize(json.loads(body))
    except ValueError:
        return Response(body, status_code=response.status_code, headers=dict(response.headers))
    headers = {k: v for k, v in response.headers.items() if k.lower() != "content-length"}
    headers["vary"] = "X-Lang"
    return Response(json.dumps(data, ensure_ascii=False).encode("utf-8"), status_code=response.status_code,
                    headers=headers, media_type="application/json")


for r in (public.router, shops.router, holds.router, push.router, team.router, auth.router, account.router, sound.router,
          sound.public, admin.router):
    app.include_router(r, prefix="/api/v1")


# Modèles de diagnostic chargés ? Le site affiche « DALIL se prépare » tant que ce n'est pas le cas.
if get_settings().env == "production":   # pas de démarrage en production avec des réglages de développement
    from .config import production_problems
    if _problems := production_problems(get_settings()):
        raise RuntimeError("Réglages de production incomplets : " + " ; ".join(_problems))

READY = threading.Event()
# Modèles réellement chargés au démarrage : une recherche hybride retombée sur les mots-clés se voit dans /health
MODELS: dict[str, bool] = {}


@app.get("/health")
@app.get("/api/v1/health")   # même adresse que le reste de l'API, pour le relais du site
def health():
    return {"status": "ok", "ready": READY.is_set(), "models": MODELS}


def warmup() -> None:
    """Charge classifieur, index de recherche et modèles de vecteurs avec un diagnostic factice. Les vrais
    diagnostics qui arrivent pendant ce temps attendent la fin du chargement (verrou) au lieu de le refaire."""
    from .db import SessionLocal
    from .services.diagnosis.classifier import get_classifier
    from .services.diagnosis.embeddings import get_embedder, get_reranker, preimport
    from .services.diagnosis.pipeline import DiagnosisInput, run_diagnosis
    from .services.diagnosis.retrieval import MODELS_LOCK

    log = logging.getLogger("dalil.warmup")
    t0 = time.time()
    try:
        with MODELS_LOCK:   # les vrais diagnostics attendent ici au lieu de charger les modèles une seconde fois
            # Les trois modèles se chargent en parallèle : 31-39 s -> 13-18 s sur le portable (27/11/2026).
            loaders = [get_classifier]
            if get_settings().retrieval_mode == "hybrid":
                preimport()   # imports résolus ici, une fois : pas sûrs entre fils (voir preimport)
                loaders += [get_embedder, get_reranker]
            threads = [threading.Thread(target=f, name=f"dalil-{f.__name__}") for f in loaders]
            for th in threads:
                th.start()
            for th in threads:
                th.join()
            if get_settings().retrieval_mode == "hybrid":
                MODELS.update(embedder=get_embedder() is not None, reranker=get_reranker() is not None)
                if not all(MODELS.values()):
                    log.warning("Recherche hybride incomplète (%s) : vérifier ml/artifacts et l'installation", MODELS)
            with SessionLocal() as db:   # index des mots-clés et vecteurs, avec un diagnostic factice
                run_diagnosis(db, DiagnosisInput(text="bruit métallique au freinage"), use_llm=False)
        log.warning("Modèles de diagnostic prêts en %.0f s", time.time() - t0)
    except Exception as e:  # base vide ou pas encore migrée : le premier diagnostic chargera les modèles
        log.warning("Préchargement des modèles impossible (%s)", e)
    finally:
        READY.set()   # même en cas d'échec : ne pas annoncer un chargement qui n'aura pas lieu


@app.on_event("startup")
def start_warmup() -> None:
    if get_settings().warmup:
        threading.Thread(target=warmup, name="dalil-warmup", daemon=True).start()
    else:
        READY.set()
    hour = getattr(get_settings(), "push_daily_hour", -1)
    if 0 <= hour <= 23:   # rappels du jour envoyés par l'API quand l'hébergement n'a pas de planificateur
        from .notifications import start_daily_loop
        start_daily_loop(hour)
