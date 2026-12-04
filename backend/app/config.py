"""Configuration centrale, lue depuis les variables d'environnement (fichier .env accepté)."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="DALIL_", extra="ignore")

    # Base : PostgreSQL en Docker ; SQLite en repli pour le portable et les tests.
    database_url: str = f"sqlite:///{(REPO_ROOT / 'backend' / 'dalil.db').as_posix()}"

    jwt_secret: str = "dev-only-secret-change-me-in-production-0123456789"
    jwt_ttl_hours: int = 24 * 30
    otp_ttl_minutes: int = 10
    # Numéros qui deviennent administrateurs à leur première connexion (séparés par des virgules).
    admin_phones: str = ""
    # Fournisseur SMS : "console" écrit le code dans le journal (développement).
    sms_provider: str = "console"
    # Notifications envoyées par DALIL (Web Push) : « console » (gardées en mémoire, tests et développement) ou
    # « webpush » (envoi réel, https obligatoire). Clés VAPID créées par `python -m app.push_keys`, jamais dans git.
    push_provider: str = "console"
    push_vapid_public_key: str = ""
    push_vapid_private_key: str = ""
    push_subject: str = ""   # adresse de contact exigée par les services d'envoi : « mailto:... » ou « https://... »
    push_daily_hour: int = -1   # 0 à 23 : rappels du jour lancés par l'API à cette heure (Alger) ; -1 : par une commande
    # Code fixe pour les tests de bout en bout (Playwright). Ignoré sauf avec sms_provider = "console".
    otp_test_code: str = ""

    # Modèle de langage derrière une interface unique : none | anthropic | openai_compat
    llm_provider: str = "none"
    llm_model: str = "claude-sonnet-5-5"
    llm_base_url: str = ""  # pour openai_compat (llama.cpp, Ollama, vLLM servant le modèle affiné)
    llm_api_key: str = ""
    llm_monthly_call_cap: int = 2000
    # Au-delà de ce délai (secondes) la chaîne rend le classement du classifieur. 120 s : le modèle affiné sert
    # un diagnostic en 20 à 45 s sur processeur, et la précision passe avant la vitesse (décision du 15/11/2026).
    llm_timeout: float = 120.0
    llm_cache_ttl: int = 7 * 24 * 3600  # durée de vie du cache des réponses du modèle de langage (secondes)

    # Diagnostic
    confidence_threshold: float = 0.15  # sous ce seuil : « je ne sais pas »
    clarify_margin: float = 0.12  # écart top1/top2 sous lequel on pose des questions
    classifier_path: str = str(REPO_ROOT / "ml" / "artifacts" / "baseline_tfidf_lr.joblib")
    model_version: str = "baseline-tfidf-lr-v0"
    # Son du moteur : modèle général facultatif (carnet Kaggle 06_sons) ; absent -> empreinte seule
    sound_model_path: str = str(REPO_ROOT / "ml" / "artifacts" / "sons" / "sons_onnx")
    sound_engine_min: float = 0.15       # sous ce seuil, la prise est refusée (vrais extraits : 2 % des moteurs en panne refusés à 0,15, 6 % à 0,3)
    sound_anomaly_threshold: float = 0.5

    # Recherche : "keyword" (TF-IDF, sans modèle à charger) ou "hybrid" (mots-clés + vecteurs Qwen3-Embedding,
    # reclassés par bge-reranker-v2-m3). Les modèles et vecteurs viennent du carnet Kaggle 05_vecteurs
    # (`python ml/load_vectors.py`). Si un fichier manque, la recherche retombe sur « keyword ».
    retrieval_mode: str = "keyword"
    embedding_model_path: str = str(REPO_ROOT / "ml" / "artifacts" / "qwen3-embedding-0.6b")
    reranker_model_path: str = str(REPO_ROOT / "ml" / "artifacts" / "bge-reranker-v2-m3")
    vectors_path: str = str(REPO_ROOT / "ml" / "artifacts" / "vectors")
    # Reclassement sur processeur (mesuré le 17/11/2026 sur le portable, 4 requêtes) : 20 passages x 512 jetons en
    # float32 = 23,5 s par diagnostic ; 10 x 256 en int8 = 2,9 s. Précision vérifiée avec ml/evaluate.py (ml/README.md).
    rerank_pool: int = 10
    rerank_max_len: int = 256
    rerank_int8: bool = True
    # Textes longs (vrais messages de 800 à 900 caractères : jusqu'à 10,5 s, 26/11/2026). La recherche ne lit que le
    # début du texte (le symptôme y est presque toujours) ; le classifieur lit tout. 0 = texte entier.
    retrieval_query_chars: int = 0
    embed_int8: bool = False  # modèle des vecteurs de la requête en int8, comme le reclassement

    diagnosis_rate_per_minute: int = 20
    otp_rate_per_minute: int = 5
    login_rate_per_minute: int = 10   # connexions et inscriptions par adresse IP
    feedback_rate_per_minute: int = 30  # retours et contacts, par adresse IP
    # Toutes les requêtes d'une même adresse IP, par minute (épuisement du serveur) ; 0 = sans limite
    global_rate_per_minute: int = 600
    # Échecs de mot de passe sur un même numéro avant blocage de 15 minutes (essais répartis sur plusieurs adresses)
    login_max_failures: int = 10
    # Codes SMS envoyés à un même numéro, par heure (fraude aux SMS surtaxés, harcèlement d'un numéro)
    otp_per_phone_per_hour: int = 5
    # Administration réservée aux comptes avec double authentification (obligatoire en production)
    admin_require_2fa: bool = False
    # Pages /docs, /redoc et /openapi.json : jamais en production (elles décrivent toute l'API à un attaquant)
    expose_docs: bool = True
    # Taille maximale d'une requête (octets) : import Excel de 5 Mo et un peu de marge
    max_body_bytes: int = 6 * 1024 * 1024
    # Clé de chiffrement des secrets de double authentification, séparée de la clé des jetons : changer
    # DALIL_JWT_SECRET (fuite) ne rend plus ces secrets illisibles. Vide = dérivée de DALIL_JWT_SECRET (portable, tests).
    totp_key: str = ""
    # Journal de sécurité gardé 6 mois, puis effacé par la tâche du jour (python -m app.notifications)
    security_log_days: int = 180
    # Limiteurs partagés entre plusieurs processus ou serveurs (redis://hote:6379/0) ; vide = en mémoire (un processus)
    redis_url: str = ""
    # Connexion gardée dans un cookie HttpOnly (illisible par un script injecté) plutôt que dans le navigateur
    session_cookie: bool = True
    # Charge les modèles de diagnostic au démarrage (en arrière-plan) : le premier diagnostic ne paie pas
    # ~1 min de chargement de la recherche hybride.
    warmup: bool = True
    # Index des mots-clés (TF-IDF sur ~9 600 passages : 60 à 120 s à recalculer sur le portable) gardé sur disque,
    # reconnu par une empreinte du contenu de la base. Vide = pas de cache.
    index_cache_dir: str = str(REPO_ROOT / "data" / "processed" / "index_cache")
    cors_origins: str = "http://localhost:3000"
    # En-tête qui porte l'adresse réelle du client derrière le frontal (security.client_ip) ; vide = jamais lu
    proxy_ip_header: str = "x-real-ip"
    # Hébergement d'essai (site sur Vercel, API ailleurs) : le site joint à chaque appel l'adresse du client
    # (x-dalil-client) et cette clé partagée (x-dalil-proxy-key) ; vide = mécanisme désactivé
    proxy_secret: str = ""
    # "production" : refuse de démarrer avec les réglages de développement (clé par défaut, code SMS fixe...)
    env: str = "development"

    data_dir: str = str(REPO_ROOT / "data")
    # Recherche d'adresse des magasins (Nominatim, OpenStreetMap) ; vide = désactivée (tests, hors ligne)
    geocoder_url: str = "https://nominatim.openstreetmap.org/search"
    # Photos des produits et des devantures (services/media.py), hors git
    media_dir: str = str(REPO_ROOT / "data" / "uploads")
    # "disk" (dossier media_dir) ou "db" (table media_blobs : hébergement sans disque durable, Space Hugging Face)
    media_backend: str = "disk"


DEV_SECRET = "dev-only-secret-change-me-in-production-0123456789"


def production_problems(s: "Settings") -> list[str]:
    """Réglages de développement interdits en production (DALIL_ENV=production) : l'API refuse de démarrer."""
    problems = []
    if s.jwt_secret == DEV_SECRET or len(s.jwt_secret) < 32:
        problems.append("DALIL_JWT_SECRET : clé par défaut ou trop courte (32 caractères au moins, tirés au hasard)")
    if s.otp_test_code:
        problems.append("DALIL_OTP_TEST_CODE : code de connexion fixe des tests, à vider")
    if "dalil-dev" in s.database_url:
        problems.append("DALIL_DATABASE_URL : mot de passe de base de développement")
    if s.database_url.startswith("sqlite"):
        problems.append("DALIL_DATABASE_URL : SQLite est réservé au portable et aux tests ; PostgreSQL en production")
    if not s.admin_require_2fa:
        problems.append("DALIL_ADMIN_REQUIRE_2FA : la double authentification des administrateurs est obligatoire")
    origins = [o.strip() for o in s.cors_origins.split(",") if o.strip()]
    if any(o == "*" or "localhost" in o or "127.0.0.1" in o or o.startswith("http://") for o in origins):
        problems.append("DALIL_CORS_ORIGINS : seulement l'adresse https du site (ni *, ni localhost, ni http://)")
    if len(s.totp_key) < 32:
        problems.append("DALIL_TOTP_KEY : clé de chiffrement de la double authentification (32 caractères au moins)")
    if s.totp_key and s.totp_key == s.jwt_secret:
        problems.append("DALIL_TOTP_KEY : doit être différente de DALIL_JWT_SECRET")
    if s.jwt_ttl_hours > 24 * 30:
        problems.append("DALIL_JWT_TTL_HOURS : 30 jours au plus")
    if s.push_provider == "webpush" and not s.push_vapid_private_key:
        problems.append("DALIL_PUSH_VAPID_PRIVATE_KEY : clé absente (python -m app.push_keys)")
    return problems


@lru_cache
def get_settings() -> Settings:
    return Settings()
