"""API DALIL — préfixe /api/v1, documentation OpenAPI sur /docs."""
import json
import logging
import threading
import time

from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import DataError, IntegrityError

from .config import get_settings
from .routers import account, admin, auth, holds, mechanic, opinions, public, push, ratings, shops, sound, team, used_car
from .services.translation import localize, wants_arabic

# Documentation de l'API (/docs, /redoc, /openapi.json) : fermée en production, elle décrirait toute l'API à un attaquant
_DOCS = get_settings().expose_docs and get_settings().env != "production"
app = FastAPI(
    title="DALIL API",
    version="0.1.0",
    description="Diagnostic automobile assisté et localisation de pièces détachées, partout en Algérie.",
    docs_url="/docs" if _DOCS else None,
    redoc_url="/redoc" if _DOCS else None,
    openapi_url="/openapi.json" if _DOCS else None,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in get_settings().cors_origins.split(",") if o.strip() and o.strip() != "*"],
    allow_credentials=False,   # le jeton voyage dans l'en-tête Authorization, jamais dans un cookie
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "X-Lang", "Accept", "Accept-Language",
                   "X-Dalil-Device"],
    max_age=600,
)

# En-têtes de sécurité de chaque réponse de l'API (le site a les siens dans next.config.mjs, le frontal dans Caddyfile)
SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Cross-Origin-Resource-Policy": "same-site",
    # Une réponse de l'API n'est jamais une page : aucun script, aucun cadre, même ouverte directement
    "Content-Security-Policy": "default-src 'none'; img-src 'self'; frame-ancestors 'none'; base-uri 'none'",
}
# Réponses propres à un compte : jamais gardées par un cache (navigateur, relais, téléphone partagé)
PRIVATE_PREFIXES = ("/api/v1/me/", "/api/v1/auth", "/api/v1/admin", "/api/v1/part-requests", "/api/v1/diagnosis")


@app.middleware("http")
async def security_layer(request: Request, call_next):
    """Taille maximale des requêtes, limite globale par adresse IP, en-têtes de sécurité, accès refusés journalisés."""
    from .security import global_limiter, client_ip, security_event

    path = request.url.path
    s = get_settings()
    length = request.headers.get("content-length")
    if length and (not length.isdigit() or int(length) > getattr(s, "max_body_bytes", 6 * 1024 * 1024)):
        return JSONResponse({"detail": "Requête trop lourde"}, status_code=413)
    limited = getattr(s, "global_rate_per_minute", 0) and path not in ("/health", "/api/v1/health")
    if limited and not global_limiter.hit(client_ip(request)):
        security_event("rate_limited", request, detail=f"global {path}"[:300])
        return JSONResponse({"detail": "Trop de demandes, réessayez dans une minute"}, status_code=429,
                            headers={"Retry-After": "60"})
    response = await call_next(request)
    for k, v in SECURITY_HEADERS.items():
        response.headers.setdefault(k, v)
    # Pages d'un compte : jamais en cache. Autre réponse lue connecté : no-store sauf si elle a déjà sa règle (photos
    # publiques, nom tiré au hasard et contenu figé : cache long)
    if path == "/api/v1/me" or path.startswith(PRIVATE_PREFIXES) or (request.headers.get("authorization") and "cache-control" not in response.headers):
        response.headers["Cache-Control"] = "no-store"
    if response.status_code == 403:   # tentative d'accès à ce qui n'est pas à soi : gardée au journal de sécurité
        security_event("forbidden", request, detail=f"{request.method} {path}"[:300])
    return response


@app.exception_handler(OverflowError)
@app.exception_handler(DataError)
async def impossible_value(request: Request, exc: Exception):
    """Identifiant trop grand pour la base (« /shops/99999999999999999999 ») : il n'existe pas, ce n'est pas une panne."""
    return JSONResponse({"detail": "Introuvable"}, status_code=404)


@app.exception_handler(IntegrityError)
async def broken_link(request: Request, exc: IntegrityError):
    """Élément cité qui n'existe pas (ou plus) : la base refuse, le client reçoit un message et non une erreur 500."""
    logging.getLogger("dalil.api").warning("Écriture refusée par la base sur %s %s", request.method, request.url.path)
    return JSONResponse({"detail": "Un des éléments envoyés n'existe pas ou plus : rechargez la page"}, status_code=422)


@app.exception_handler(Exception)
async def unexpected_error(request: Request, exc: Exception):
    """Erreur imprévue : journalisée en entier sur le serveur, jamais montrée au client (ni trace, ni version)."""
    logging.getLogger("dalil.api").exception("Erreur sur %s %s", request.method, request.url.path)
    return JSONResponse({"detail": "Erreur interne : réessayez plus tard"}, status_code=500)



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
          sound.public, ratings.router, mechanic.router, opinions.router, used_car.router, admin.router):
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


@app.exception_handler(RequestValidationError)
async def _invalid(_request: Request, exc: RequestValidationError) -> JSONResponse:
    """Données refusées (422), sans recopier la valeur reçue : un nombre infini ou « NaN » ne s'écrit pas en JSON et
    transformait le refus en erreur 500 ; un mot de passe mal saisi n'a pas non plus à revenir dans la réponse."""
    errors = [{k: v for k, v in e.items() if k != "input"} for e in exc.errors()]
    return JSONResponse({"detail": jsonable_encoder(errors)}, status_code=422)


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
