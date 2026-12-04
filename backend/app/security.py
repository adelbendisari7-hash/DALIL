"""Connexion par mot de passe (ou par code SMS, gardé pour plus tard), jetons JWT, contrôle des rôles, limitation de débit."""
from __future__ import annotations

import base64
import hashlib
import hmac
import ipaddress
import struct
import logging
import re
import secrets
import threading
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import delete
from sqlalchemy.orm import Session

from .config import get_settings
from .db import get_db
from .models import AdminAction, RevokedToken, SecurityEvent, User

log = logging.getLogger("dalil.auth")
bearer = HTTPBearer(auto_error=False)

PHONE_RE = re.compile(r"^(?:\+213|0)(5|6|7)\d{8}$")


def normalize_phone(raw: str) -> str:
    """Normalise un numéro mobile algérien au format +213XXXXXXXXX."""
    p = re.sub(r"[\s.\-()]", "", raw or "")
    if p.startswith("00213"):
        p = "+" + p[2:]
    if not PHONE_RE.match(p):
        raise HTTPException(422, "Numéro de mobile algérien invalide (ex. 0550 12 34 56)")
    return "+213" + p[-9:]


# Mots de passe : scrypt de la bibliothèque standard (pas de dépendance), sel aléatoire par mot de passe.
SCRYPT_N, SCRYPT_R, SCRYPT_P = 2**14, 8, 1
MIN_PASSWORD = 8


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    h = hashlib.scrypt(password.encode(), salt=salt, n=SCRYPT_N, r=SCRYPT_R, p=SCRYPT_P, dklen=32)
    return f"scrypt${SCRYPT_N}${SCRYPT_R}${SCRYPT_P}${salt.hex()}${h.hex()}"


def verify_password(password: str, stored: str | None) -> bool:
    if not stored:
        hashlib.scrypt(b"x", salt=b"0" * 16, n=SCRYPT_N, r=SCRYPT_R, p=SCRYPT_P, dklen=32)  # même durée : rien ne fuit
        return False
    try:
        _, n, r, p, salt, h = stored.split("$")
        got = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=int(n), r=int(r), p=int(p), dklen=32)
    except ValueError:
        return False
    return hmac.compare_digest(got.hex(), h)


def temporary_password() -> str:
    """Mot de passe provisoire donné par l'administrateur (mot de passe oublié) : 10 caractères lisibles."""
    alphabet = "abcdefghjkmnpqrstuvwxyz23456789"
    return "".join(secrets.choice(alphabet) for _ in range(10))


def hash_code(phone: str, code: str) -> str:
    key = get_settings().jwt_secret.encode()
    return hmac.new(key, f"{phone}:{code}".encode(), hashlib.sha256).hexdigest()


def new_otp() -> str:
    """Code à 6 chiffres. `otp_test_code` (tests de bout en bout dans un navigateur, qui ne lit pas la console)
    n'est honoré qu'avec le fournisseur SMS « console » : jamais avec un vrai envoi de SMS."""
    s = get_settings()
    if s.otp_test_code:
        if s.sms_provider == "console":
            return s.otp_test_code
        log.error("DALIL_OTP_TEST_CODE ignoré : réservé au fournisseur SMS « console »")
    return f"{secrets.randbelow(10**6):06d}"


class SmsSender:
    """Interface d'envoi SMS ; le fournisseur réel est choisi à la mise en ligne."""

    def send(self, phone: str, text: str) -> None:  # pragma: no cover - interface
        raise NotImplementedError


class ConsoleSms(SmsSender):
    last: dict[str, str] = {}

    def send(self, phone: str, text: str) -> None:
        ConsoleSms.last[phone] = text
        log.warning("[SMS console] %s : %s", phone, text)


def get_sms_sender() -> SmsSender:
    return ConsoleSms()


def create_token(user: User, mfa: bool = False) -> str:
    """Jeton de connexion. `ver` : version des jetons du compte (changement de mot de passe, « déconnecter tous les
    appareils » : les anciens ne valent plus rien) ; `jti` : identifiant, pour révoquer ce jeton seul (déconnexion) ;
    `mfa` : connexion faite avec la double authentification."""
    s = get_settings()
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user.id),
        "role": user.role,
        "ver": user.token_version or 0,
        "mfa": bool(mfa),
        "jti": secrets.token_urlsafe(12),
        "iat": now,
        "exp": now + timedelta(hours=s.jwt_ttl_hours),
    }
    return jwt.encode(payload, s.jwt_secret, algorithm="HS256")


def decode_token(token: str) -> dict:
    """Signature vérifiée, algorithme imposé (HS256 seul : « none » et les autres sont refusés), expiration exigée."""
    return jwt.decode(token, get_settings().jwt_secret, algorithms=["HS256"],
                      options={"require": ["exp", "sub", "iat"]})


def current_claims(creds: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict | None:
    if not creds:
        return None
    try:
        return decode_token(creds.credentials)
    except jwt.PyJWTError:
        raise HTTPException(401, "Jeton invalide ou expiré")


def current_user_optional(
    claims: dict | None = Depends(current_claims), db: Session = Depends(get_db)
) -> User | None:
    if claims is None:
        return None
    try:
        user = db.get(User, int(claims["sub"]))
    except (TypeError, ValueError):
        raise HTTPException(401, "Jeton invalide ou expiré")
    # Compte supprimé, jetons d'avant un changement de mot de passe, ou jeton révoqué (déconnexion)
    if (user is None or user.phone.startswith("supprime-") or claims.get("ver", 0) != (user.token_version or 0)
            or (claims.get("jti") and db.get(RevokedToken, claims["jti"]))):
        raise HTTPException(401, "Session terminée : reconnectez-vous")
    return user


def current_user(user: User | None = Depends(current_user_optional)) -> User:
    if user is None:
        raise HTTPException(401, "Connexion requise")
    return user


def require_role(*roles: str):
    def dep(user: User = Depends(current_user), claims: dict | None = Depends(current_claims)) -> User:
        if user.role not in roles and user.role != "admin":
            raise HTTPException(403, "Accès refusé")
        # Administration : double authentification exigée (DALIL_ADMIN_REQUIRE_2FA, obligatoire en production)
        if "admin" in roles and user.role == "admin" and get_settings().admin_require_2fa:
            if not user.totp_enabled_at:
                raise HTTPException(403, {"code": "2fa_setup_required",
                                          "message": "Activez la double authentification dans « Mon compte » "
                                                     "pour accéder à l'administration"})
            if not (claims or {}).get("mfa"):
                raise HTTPException(403, {"code": "2fa_required",
                                          "message": "Reconnectez-vous avec le code de votre application "
                                                     "d'authentification"})
        return user

    return dep


require_admin = require_role("admin")


def revoke(db: Session, claims: dict) -> None:
    """Déconnexion : ce jeton ne vaut plus rien, même avant son expiration. Les révocations expirées sont effacées."""
    now = datetime.now(timezone.utc)
    db.execute(delete(RevokedToken).where(RevokedToken.expires_at < now))
    if claims.get("jti") and not db.get(RevokedToken, claims["jti"]):
        db.add(RevokedToken(jti=claims["jti"], expires_at=datetime.fromtimestamp(claims["exp"], timezone.utc)))


def log_admin(db: Session, user: User, action: str, target: str | None = None, details: dict | None = None):
    db.add(AdminAction(user_id=user.id, action=action, target=target, details=details))


def client_ip(request: Request) -> str:
    """Adresse du client. Derrière le frontal de production (Caddy, deploy/Caddyfile), toutes les requêtes arrivent
    par le relais du site : l'adresse réelle est dans l'en-tête X-Real-IP, que le frontal écrase toujours. On ne le
    croit que si la requête vient d'un relais de confiance (adresse locale ou réseau privé du serveur) ; venu
    directement d'Internet, il est ignoré (sinon n'importe qui choisirait son adresse et contournerait les limites)."""
    host = request.client.host if request.client else "anon"
    secret = get_settings().proxy_secret
    if secret and hmac.compare_digest(request.headers.get("x-dalil-proxy-key", ""), secret):
        real = (request.headers.get("x-dalil-client") or "").split(",")[0].strip()
        if real and len(real) <= 64:
            return real   # site sur Vercel : adresse du client transmise avec la clé partagée
    header = get_settings().proxy_ip_header
    if header and _trusted_proxy(host):
        real = (request.headers.get(header) or "").strip()
        if real and len(real) <= 64:
            return real
    return host


def _trusted_proxy(host: str) -> bool:
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return False
    return ip.is_loopback or ip.is_private


class RateLimiter:
    """Limiteur à fenêtre glissante, en mémoire (suffisant pour un seul processus). Les clients silencieux sont
    oubliés : la mémoire ne grossit pas sans fin sous une avalanche d'adresses différentes."""

    MAX_KEYS = 50_000

    def __init__(self, per_minute: int, window: float = 60.0, name: str = "limit"):
        self.per_minute = per_minute
        self.window = window
        self.name = name
        self.hits: dict[str, deque] = defaultdict(deque)
        self._lock = threading.Lock()

    def hit(self, key: str) -> bool:
        """Compte un passage ; False si la limite est dépassée."""
        now = time.monotonic()
        with self._lock:
            if len(self.hits) > self.MAX_KEYS:
                self._purge(now)
            q = self.hits[key]
            while q and now - q[0] > self.window:
                q.popleft()
            if len(q) >= self.per_minute:
                return False
            q.append(now)
            return True

    def _purge(self, now: float) -> None:
        for k in [k for k, q in self.hits.items() if not q or now - q[-1] > self.window]:
            del self.hits[k]
        if len(self.hits) > self.MAX_KEYS:   # avalanche : on repart de zéro plutôt que de saturer la mémoire
            self.hits.clear()

    def __call__(self, request: Request) -> None:
        if not self.hit(client_ip(request)):
            security_event("rate_limited", request, detail=f"{self.name} {request.scope.get('path', '')}"[:300])
            raise HTTPException(429, "Trop de demandes, réessayez dans une minute")


diagnosis_limiter = RateLimiter(get_settings().diagnosis_rate_per_minute, name="diagnostic")
feedback_limiter = RateLimiter(get_settings().feedback_rate_per_minute, name="retours")
otp_limiter = RateLimiter(get_settings().otp_rate_per_minute, name="sms")
login_limiter = RateLimiter(get_settings().login_rate_per_minute, name="connexion")   # par adresse IP
# Toutes les requêtes d'une adresse IP (protection contre l'épuisement du serveur), main.py
global_limiter = RateLimiter(get_settings().global_rate_per_minute, name="global")


class FailureLock:
    """Blocage par compte (et non par adresse IP) : au-delà de `max_failures` échecs en `window` secondes, ce
    numéro est bloqué jusqu'à la fin de la fenêtre. Arrête les essais de mots de passe répartis sur beaucoup
    d'adresses (credential stuffing). Le blocage est temporaire : un tiers ne peut pas fermer un compte pour de bon."""

    def __init__(self, max_failures: int, window: float):
        self.limiter = RateLimiter(max_failures, window=window, name="blocage")

    def locked(self, key: str) -> bool:
        q = self.limiter.hits.get(key)
        now = time.monotonic()
        return bool(q) and sum(1 for t in q if now - t <= self.limiter.window) >= self.limiter.per_minute

    def fail(self, key: str) -> None:
        self.limiter.hit(key)

    def reset(self, key: str) -> None:
        self.limiter.hits.pop(key, None)


login_lock = FailureLock(get_settings().login_max_failures, 15 * 60)
# SMS envoyés à un même numéro par heure (DALIL_OTP_PER_PHONE_PER_HOUR, 5 par défaut)
otp_phone_limiter = RateLimiter(get_settings().otp_per_phone_per_hour, window=3600, name="sms-numero")


def client_hash(request: Request) -> str:
    """Empreinte courte et non réversible du client (HMAC de l'adresse IP avec la clé du serveur) : sert à compter
    les retours par client sans conserver d'adresse IP (collecte minimale, section 10)."""
    ip = client_ip(request)
    return hmac.new(get_settings().jwt_secret.encode(), f"client:{ip}".encode(), hashlib.sha256).hexdigest()[:16]


sec_log = logging.getLogger("dalil.securite")


def security_event(kind: str, request: Request | None = None, user_id: int | None = None, detail: str | None = None,
                   db: Session | None = None) -> None:
    """Écrit un événement de sécurité dans le journal et dans la table `security_events` (page Admin > Sécurité).
    Ne casse jamais la requête : une erreur d'écriture est seulement journalisée."""
    ch = client_hash(request) if request is not None else None
    sec_log.warning("[securite] %s client=%s compte=%s %s", kind, ch, user_id, detail or "")
    try:
        ev = SecurityEvent(kind=kind[:40], client_hash=ch, user_id=user_id, detail=(detail or "")[:300] or None)
        if db is not None:
            db.add(ev)
            return
        from .db import SessionLocal
        with SessionLocal() as own:
            own.add(ev)
            own.commit()
    except Exception as e:  # table absente (base pas encore migrée) : le journal suffit
        sec_log.error("Journal de sécurité impossible à écrire : %s", e)


# --- Double authentification (TOTP, RFC 6238), sans dépendance ---------------------------------------------------

TOTP_STEP, TOTP_DIGITS = 30, 6


def _fernet():
    from cryptography.fernet import Fernet
    key = hashlib.sha256(("dalil-totp:" + get_settings().jwt_secret).encode()).digest()
    return Fernet(base64.urlsafe_b64encode(key))


def new_totp_secret() -> str:
    return base64.b32encode(secrets.token_bytes(20)).decode().rstrip("=")


def encrypt_secret(secret: str) -> str:
    """Le secret de double authentification est chiffré dans la base (une copie de la base ne suffit pas)."""
    return _fernet().encrypt(secret.encode()).decode()


def decrypt_secret(stored: str) -> str:
    return _fernet().decrypt(stored.encode()).decode()


def totp_code(secret: str, step: int) -> str:
    key = base64.b32decode(secret + "=" * (-len(secret) % 8))
    digest = hmac.new(key, struct.pack(">Q", step), hashlib.sha1).digest()
    off = digest[-1] & 0x0F
    value = (struct.unpack(">I", digest[off:off + 4])[0] & 0x7FFFFFFF) % 10**TOTP_DIGITS
    return f"{value:0{TOTP_DIGITS}d}"


def totp_match(secret: str, code: str, last_step: int | None, now: float | None = None) -> int | None:
    """Pas de temps accepté (l'actuel, le précédent ou le suivant : décalage d'horloge du téléphone), ou None.
    Un pas déjà utilisé est refusé : un code intercepté ne resert pas."""
    code = (code or "").strip().replace(" ", "")
    if not (code.isdigit() and len(code) == TOTP_DIGITS):
        return None
    current = int((now if now is not None else time.time()) // TOTP_STEP)
    for step in (current - 1, current, current + 1):
        if hmac.compare_digest(totp_code(secret, step), code) and (last_step is None or step > last_step):
            return step
    return None


def totp_uri(secret: str, label: str) -> str:
    from urllib.parse import quote
    return f"otpauth://totp/DALIL:{quote(label)}?secret={secret}&issuer=DALIL&digits={TOTP_DIGITS}&period={TOTP_STEP}"


def check_totp(db: Session, user: User, code: str | None) -> bool:
    """Vérifie le code de l'application d'authentification et retient le pas utilisé."""
    if not user.totp_secret:
        return False
    step = totp_match(decrypt_secret(user.totp_secret), code or "", user.totp_last_step)
    if step is None:
        return False
    user.totp_last_step = step
    return True
