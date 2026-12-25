"""Inscription et connexion par mot de passe (27/11/2026 : les SMS sont payants, la vérification du numéro par SMS
reviendra avec un fournisseur). Les routes /otp/* restent pour ce jour-là et pour le mode démonstration."""
from __future__ import annotations

import hmac
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, object_session

from ..config import get_settings
from ..db import get_db
from ..services.geo import place
from ..models import (Commune, MechanicJob, SecondOpinion, ShopRating, DiagnosisSession, NotificationSent, OtpCode, PartRequest, PlateReport, PriceWatch,
                      PushSubscription, Shop, ShopMember, User, UserVehicle)
from ..services.media import storage
from ..schemas import (LoginIn, MePatch, OtpRequest, OtpVerify, PasswordChange, RegisterIn, TotpCode, TotpDisableIn,
                       TotpSetupIn, password_without_phone)
from ..security import (
    check_totp,
    clear_session_cookie,
    new_backup_codes,
    set_session_cookie,
    create_token,
    current_claims,
    current_user,
    encrypt_secret,
    login_lock,
    new_totp_secret,
    otp_phone_limiter,
    revoke,
    security_event,
    totp_uri,
    get_sms_sender,
    hash_code,
    hash_password,
    login_limiter,
    new_otp,
    normalize_phone,
    otp_limiter,
    verify_password,
)

router = APIRouter(prefix="/auth")
MAX_ATTEMPTS = 5


def _user_out(u: User) -> dict:
    db = object_session(u)
    return {"place": place(db, u.commune_id) if db else None,"id": u.id, "phone": u.phone, "role": u.role, "name": u.name, "lang": u.lang,
            "consent": u.consent_at is not None,
            "first_name": u.first_name, "last_name": u.last_name, "email": u.email, "commune_id": u.commune_id,
            "birth_date": u.birth_date.isoformat() if u.birth_date else None,
            # compte client complet : prénom, nom (et téléphone, vérifié par SMS) ; le site le demande sinon
            "complete": bool(u.first_name and u.last_name), "has_password": u.password_hash is not None,
            "totp": u.totp_enabled_at is not None, "backup_codes_left": len(u.totp_backup_codes or []), "phone_verified": u.phone_verified_at is not None}


def _issue(response: Response, request: Request, user: User, mfa: bool = False) -> str:
    """Nouveau jeton : renvoyé (applications, tests) et posé dans le cookie HttpOnly du site."""
    token = create_token(user, mfa=mfa)
    set_session_cookie(response, request, token)
    return token


def _role_for(phone: str, verified: bool) -> str:
    """Rôle d'un nouveau compte. Un numéro de DALIL_ADMIN_PHONES ne devient administrateur que s'il est prouvé (code
    SMS) : en production, une inscription par mot de passe ne prouve pas le numéro, sinon n'importe qui taperait le
    numéro d'un administrateur. Sur le portable et dans les tests, il n'y a pas d'envoi de SMS : l'inscription suffit.
    Autre voie en production : `python -m app.comptes_admin` sur le serveur."""
    admins = {normalize_phone(p) for p in get_settings().admin_phones.split(",") if p.strip()}
    if phone in admins and (verified or get_settings().env != "production"):
        return "admin"
    return "driver"


def _second_factor(db: Session, request: Request, user: User, code: str | None) -> None:
    """Compte avec double authentification : le code de l'application est exigé en plus du mot de passe (ou du SMS)."""
    if not user.totp_enabled_at:
        return
    if not code:
        raise HTTPException(401, {"code": "totp_required",
                                  "message": "Code de votre application d'authentification"})
    if not check_totp(db, user, code):
        login_lock.fail(user.phone)
        security_event("totp_failed", request, user.id)
        raise HTTPException(401, {"code": "totp_invalid", "message": "Code d'authentification incorrect"})


@router.post("/register", status_code=201, dependencies=[Depends(login_limiter)])
def register(body: RegisterIn, request: Request, response: Response, db: Session = Depends(get_db)):
    phone = normalize_phone(body.phone)
    try:
        password_without_phone(body.password, phone)
    except ValueError as e:
        raise HTTPException(422, str(e)) from None
    # Un compte existant ne reçoit jamais de mot de passe par l'inscription, même s'il n'en a pas (compte créé par
    # code SMS) : sinon n'importe qui prendrait ce compte en tapant son numéro. Il se connecte par code SMS, puis
    # choisit son mot de passe dans « Mon compte ».
    if db.scalar(select(User).where(User.phone == phone)) is not None:
        raise HTTPException(409, "Ce numéro a déjà un compte : connectez-vous avec votre mot de passe")
    if not db.get(Commune, body.commune_id):
        raise HTTPException(422, "Commune inconnue : choisissez votre wilaya puis votre commune")
    role = _role_for(phone, verified=False)
    user = User(phone=phone, role=role if role == "admin" else body.role, commune_id=body.commune_id)
    db.add(user)
    user.first_name, user.last_name = body.first_name, body.last_name
    user.name = f"{body.first_name} {body.last_name}"
    user.email = body.email
    user.password_hash = hash_password(body.password)
    user.consent_at = datetime.now(timezone.utc)
    try:
        db.commit()
    except IntegrityError:   # deux inscriptions simultanées du même numéro : la base garde l'unicité
        db.rollback()
        raise HTTPException(409, "Ce numéro a déjà un compte : connectez-vous avec votre mot de passe") from None
    if user.role == "admin":
        security_event("role_admin_granted", request, user.id, "inscription", db=db)
        db.commit()
    return {"token": _issue(response, request, user), "user": _user_out(user)}


LOCKED = "Trop d'essais pour ce numéro : réessayez dans 15 minutes"


@router.post("/login", dependencies=[Depends(login_limiter)])
def login(body: LoginIn, request: Request, response: Response, db: Session = Depends(get_db)):
    try:
        phone = normalize_phone(body.phone)
    except HTTPException:
        phone = None
    if phone and login_lock.locked(phone):
        security_event("login_locked", request, detail=phone[-4:])
        raise HTTPException(429, LOCKED)
    user = db.scalar(select(User).where(User.phone == phone)) if phone else None
    # Même message que le numéro soit inconnu ou le mot de passe faux : on ne dit pas qui a un compte
    if not verify_password(body.password, user.password_hash if user else None):
        if phone:
            login_lock.fail(phone)
        security_event("login_failed", request, user.id if user else None)
        raise HTTPException(401, "Numéro ou mot de passe incorrect")
    _second_factor(db, request, user, body.totp)
    login_lock.reset(phone)
    db.commit()
    return {"token": _issue(response, request, user, mfa=user.totp_enabled_at is not None), "user": _user_out(user)}


@router.post("/me/password", dependencies=[Depends(login_limiter)])
def change_password(body: PasswordChange, request: Request, response: Response, user: User = Depends(current_user),
                    db: Session = Depends(get_db), claims: dict = Depends(current_claims)):
    """Nouveau mot de passe : tous les autres appareils sont déconnectés ; celui-ci reçoit un nouveau jeton."""
    if user.password_hash and not verify_password(body.current, user.password_hash):
        login_lock.fail(user.phone)
        security_event("password_change_failed", request, user.id)
        raise HTTPException(400, "Mot de passe actuel incorrect")
    try:
        password_without_phone(body.new, user.phone)
    except ValueError as e:
        raise HTTPException(422, str(e)) from None
    user.password_hash = hash_password(body.new)
    user.token_version = (user.token_version or 0) + 1
    security_event("password_changed", request, user.id, db=db)
    db.commit()
    return {"ok": True, "token": _issue(response, request, user, mfa=bool(claims.get("mfa")))}


@router.post("/logout", status_code=204)
def logout(response: Response, claims: dict | None = Depends(current_claims), db: Session = Depends(get_db)):
    """Déconnexion : le jeton de cet appareil ne vaut plus rien, même copié avant ; le cookie est effacé."""
    if claims:   # sans l'en-tête du site, le cookie est ignoré : un autre site ne déconnecte personne
        clear_session_cookie(response)
        revoke(db, claims)
        db.commit()


@router.post("/session")
def session_from_header(request: Request, response: Response, user: User = Depends(current_user),
                        claims: dict = Depends(current_claims)):
    """Passage au cookie : un appareil connecté avant le 04/12/2026 garde son jeton dans le navigateur ; il l'échange
    ici contre le cookie HttpOnly, puis l'oublie."""
    return {"token": _issue(response, request, user, mfa=bool(claims.get("mfa"))), "user": _user_out(user)}


@router.post("/logout-all")
def logout_all(request: Request, response: Response, user: User = Depends(current_user), db: Session = Depends(get_db),
               claims: dict = Depends(current_claims)):
    """« Déconnecter tous mes appareils » (téléphone perdu, mot de passe partagé) : seul cet appareil reste connecté."""
    user.token_version = (user.token_version or 0) + 1
    security_event("logout_all", request, user.id, db=db)
    db.commit()
    return {"token": _issue(response, request, user, mfa=bool(claims.get("mfa")))}


# --- Double authentification (application d'authentification : Google Authenticator, Aegis, Microsoft...) -------

@router.post("/me/2fa/setup", dependencies=[Depends(login_limiter)])
def totp_setup(body: TotpSetupIn, request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Étape 1 : un nouveau secret, à scanner (QR code) ou à taper dans l'application. Pas encore actif."""
    if user.totp_enabled_at:
        raise HTTPException(409, "La double authentification est déjà active")
    if user.password_hash and not verify_password(body.password or "", user.password_hash):
        login_lock.fail(user.phone)
        security_event("totp_setup_failed", request, user.id)
        raise HTTPException(400, "Mot de passe incorrect")
    secret = new_totp_secret()
    user.totp_secret, user.totp_last_step = encrypt_secret(secret), None
    db.commit()
    return {"secret": secret, "uri": totp_uri(secret, user.phone)}


@router.post("/me/2fa/enable", dependencies=[Depends(login_limiter)])
def totp_enable(body: TotpCode, request: Request, response: Response, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Étape 2 : le premier code de l'application prouve qu'elle est bien réglée ; la double authentification
    devient active et les autres appareils sont déconnectés."""
    if user.totp_enabled_at:
        raise HTTPException(409, "La double authentification est déjà active")
    if not user.totp_secret or not check_totp(db, user, body.code):
        security_event("totp_failed", request, user.id)
        raise HTTPException(400, "Code incorrect : vérifiez l'heure du téléphone et réessayez")
    user.totp_enabled_at = datetime.now(timezone.utc)
    user.token_version = (user.token_version or 0) + 1
    codes = new_backup_codes(user)
    security_event("totp_enabled", request, user.id, db=db)
    db.commit()
    return {"token": _issue(response, request, user, mfa=True), "user": _user_out(user), "backup_codes": codes}


@router.post("/me/2fa/backup-codes", dependencies=[Depends(login_limiter)])
def totp_backup_codes(body: TotpDisableIn, request: Request, user: User = Depends(current_user),
                      db: Session = Depends(get_db)):
    """Nouveaux codes de secours (les anciens ne valent plus rien) : mot de passe et code de l'application exigés."""
    if not user.totp_enabled_at:
        raise HTTPException(409, "La double authentification n'est pas active")
    if user.password_hash and not verify_password(body.password or "", user.password_hash):
        login_lock.fail(user.phone)
        raise HTTPException(400, "Mot de passe incorrect")
    if not check_totp(db, user, body.code):
        security_event("totp_failed", request, user.id)
        raise HTTPException(400, "Code d'authentification incorrect")
    codes = new_backup_codes(user)
    db.commit()
    return {"backup_codes": codes}


@router.post("/me/2fa/disable", dependencies=[Depends(login_limiter)])
def totp_disable(body: TotpDisableIn, request: Request, response: Response, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Désactivation : mot de passe et code de l'application exigés (un téléphone volé et déverrouillé ne suffit pas)."""
    if not user.totp_enabled_at:
        raise HTTPException(409, "La double authentification n'est pas active")
    if user.password_hash and not verify_password(body.password or "", user.password_hash):
        login_lock.fail(user.phone)
        security_event("totp_disable_failed", request, user.id)
        raise HTTPException(400, "Mot de passe incorrect")
    if not check_totp(db, user, body.code):
        security_event("totp_failed", request, user.id)
        raise HTTPException(400, "Code d'authentification incorrect")
    user.totp_secret = user.totp_enabled_at = user.totp_last_step = user.totp_backup_codes = None
    user.token_version = (user.token_version or 0) + 1
    security_event("totp_disabled", request, user.id, db=db)
    db.commit()
    return {"token": _issue(response, request, user), "user": _user_out(user)}


@router.post("/otp/request", dependencies=[Depends(otp_limiter)])
def otp_request(body: OtpRequest, request: Request, db: Session = Depends(get_db)):
    phone = normalize_phone(body.phone)
    if not otp_phone_limiter.hit(phone):   # fraude aux SMS et harcèlement d'un numéro : 5 codes par heure au plus
        security_event("otp_flood", request, detail=phone[-4:])
        raise HTTPException(429, "Trop de codes demandés pour ce numéro : réessayez dans une heure")
    db.execute(update(OtpCode).where(OtpCode.phone == phone, OtpCode.used.is_(False)).values(used=True))
    code = new_otp()
    db.add(OtpCode(phone=phone, code_hash=hash_code(phone, code),
                   expires_at=datetime.now(timezone.utc) + timedelta(minutes=get_settings().otp_ttl_minutes)))
    db.commit()
    get_sms_sender().send(phone, f"DALIL : votre code est {code}")
    # « console » : aucun SMS ne part (prototype) ; la page de connexion dit où lire le code. Jamais le code lui-même.
    return {"sent": True, "phone": phone, "delivery": "console" if get_settings().sms_provider == "console" else "sms"}


@router.post("/otp/verify", dependencies=[Depends(otp_limiter)])
def otp_verify(body: OtpVerify, request: Request, response: Response, db: Session = Depends(get_db)):
    phone = normalize_phone(body.phone)
    otp = db.scalar(select(OtpCode).where(OtpCode.phone == phone, OtpCode.used.is_(False)).order_by(OtpCode.id.desc()))
    if otp is None:
        raise HTTPException(400, "Aucun code en attente : demandez un nouveau code")
    exp = otp.expires_at if otp.expires_at.tzinfo else otp.expires_at.replace(tzinfo=timezone.utc)
    if exp < datetime.now(timezone.utc) or otp.attempts >= MAX_ATTEMPTS:
        otp.used = True
        db.commit()
        raise HTTPException(400, "Code expiré : demandez un nouveau code")
    if not hmac.compare_digest(otp.code_hash, hash_code(phone, body.code)):
        otp.attempts += 1
        db.commit()
        security_event("otp_failed", request)
        raise HTTPException(400, "Code incorrect")
    otp.used = True
    user = db.scalar(select(User).where(User.phone == phone))
    if user is None:
        user = User(phone=phone, role=_role_for(phone, verified=True))
        db.add(user)
        if user.role == "admin":
            security_event("role_admin_granted", request, None, f"code SMS {phone[-4:]}", db=db)
    else:
        db.commit()   # code consommé même si la double authentification échoue ensuite
        _second_factor(db, request, user, body.totp)
    user.phone_verified_at = datetime.now(timezone.utc)   # le code SMS prouve que ce numéro est le sien
    db.commit()
    return {"token": _issue(response, request, user, mfa=user.totp_enabled_at is not None), "user": _user_out(user)}


@router.get("/me")
def me(user: User = Depends(current_user)):
    return _user_out(user)


@router.patch("/me")
def me_patch(body: MePatch, request: Request, response: Response, user: User = Depends(current_user), db: Session = Depends(get_db),
             claims: dict = Depends(current_claims)):
    if body.name is not None:
        user.name = body.name
    if body.first_name is not None:
        user.first_name = body.first_name
    if body.last_name is not None:
        user.last_name = body.last_name
    if body.first_name is not None or body.last_name is not None:
        user.name = " ".join(x for x in (user.first_name, user.last_name) if x) or user.name
    if body.email is not None:
        user.email = body.email
    if body.commune_id is not None:
        if not db.get(Commune, body.commune_id):
            raise HTTPException(422, "Commune inconnue")
        user.commune_id = body.commune_id
    if body.birth_date is not None:
        user.birth_date = body.birth_date
    if body.lang is not None:
        user.lang = body.lang
    for field in body.clear:   # champs facultatifs effacés à la demande
        setattr(user, field, None)
    if body.role and user.role != "admin" and body.role != user.role:   # jamais « admin » (schéma), jamais retiré à un admin
        security_event("role_changed", request, user.id, f"{user.role} -> {body.role}", db=db)
        user.role = body.role
    if body.consent:
        user.consent_at = datetime.now(timezone.utc)
    db.commit()
    return {"token": _issue(response, request, user, mfa=bool(claims.get("mfa"))), "user": _user_out(user)}


class AccountDelete(BaseModel):
    password: str = Field("", max_length=128)


@router.delete("/me", status_code=204, dependencies=[Depends(login_limiter)])
def me_delete(request: Request, response: Response, body: AccountDelete | None = None,
              user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Suppression du compte sur demande (loi 18-07), confirmée par le mot de passe : un téléphone laissé ouvert ne
    suffit pas. Les fiches magasin restent, sans propriétaire ni son numéro personnel."""
    if user.password_hash:
        if login_lock.locked(user.phone):
            raise HTTPException(429, LOCKED)
        if not verify_password(body.password if body else "", user.password_hash):
            login_lock.fail(user.phone)
            security_event("account_delete_failed", request, user.id)
            raise HTTPException(403, "Mot de passe incorrect")
    for shop in db.scalars(select(Shop).where(Shop.owner_user_id == user.id)):
        shop.owner_user_id = None
        if shop.whatsapp == user.phone:
            shop.whatsapp = None
        if shop.phone == user.phone:   # son numéro personnel n'est plus public : la fiche attend un nouvel appel
            shop.phone, shop.status = None, "draft"
        elif shop.status == "claimed":
            shop.status = "verified"
    # Voitures et matricules supprimés ; les diagnostics restent, anonymes (sans compte ni voiture)
    for s in db.scalars(select(DiagnosisSession).where(DiagnosisSession.user_id == user.id)):
        s.user_id, s.user_vehicle_id = None, None
    for v in db.scalars(select(UserVehicle).where(UserVehicle.user_id == user.id)):
        db.delete(v)
    for r in db.scalars(select(PartRequest).where(PartRequest.user_id == user.id, PartRequest.photo_url.is_not(None))):
        storage().delete(r.photo_url)   # photos jointes à ses demandes : effacées du disque
        r.photo_url = None
    for w in db.scalars(select(PriceWatch).where(PriceWatch.user_id == user.id)):     # prix suivis
        db.delete(w)
    for r in db.scalars(select(ShopRating).where(ShopRating.user_id == user.id)):     # ses avis sur les magasins
        db.delete(r)
    for o in db.scalars(select(SecondOpinion).where(SecondOpinion.user_id == user.id)):   # avis demandés
        db.delete(o)
    for o in db.scalars(select(SecondOpinion).where(SecondOpinion.mechanic_user_id == user.id)):   # avis donnés : gardés, anonymes
        o.mechanic_user_id = None
    for job in db.scalars(select(MechanicJob).where(MechanicJob.mechanic_user_id == user.id)):   # voitures des clients
        for model in (DiagnosisSession, PartRequest):
            for row in db.scalars(select(model).where(model.mechanic_job_id == job.id)):
                row.mechanic_job_id = None
        db.delete(job)
    for m in db.scalars(select(ShopMember).where(ShopMember.user_id == user.id)):   # quitte toutes les équipes
        db.delete(m)
    for model in (PushSubscription, NotificationSent):   # plus aucune notification sur ses téléphones
        for row in db.scalars(select(model).where(model.user_id == user.id)):
            db.delete(row)
    for r in db.scalars(select(PlateReport).where(PlateReport.reporter_user_id == user.id)):
        r.reporter_user_id, r.message = None, None
    user.phone = f"supprime-{user.id}"
    user.name, user.role, user.consent_at, user.password_hash = None, "driver", None, None
    user.totp_secret = user.totp_enabled_at = user.totp_last_step = user.phone_verified_at = None
    user.totp_backup_codes = None
    clear_session_cookie(response)
    user.token_version = (user.token_version or 0) + 1   # plus aucun jeton de ce compte ne vaut
    user.first_name = user.last_name = user.email = None
    user.commune_id, user.birth_date = None, None
    db.commit()
