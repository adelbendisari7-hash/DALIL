"""Modèle de données (section 8 du cahier des charges).

Choix de portabilité : le même code tourne sur PostgreSQL (cible) et SQLite (repli local).
- Positions : colonnes `lat`/`lng` ; sur PostgreSQL, la migration ajoute une colonne PostGIS
  `geom` générée à partir d'elles, avec un index GIST.
- Vecteurs : type `Embedding` = pgvector sur PostgreSQL, JSON ailleurs.
- Tableaux (`synonyms[]`, `dtc_codes[]`) : JSON.
"""
from __future__ import annotations

from datetime import date, datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    LargeBinary,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import TypeDecorator

from .db import Base

EMBEDDING_DIM = 1024  # Qwen3-Embedding-0.6B


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Embedding(TypeDecorator):
    impl = JSON
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == "postgresql":
            from pgvector.sqlalchemy import Vector

            return dialect.type_descriptor(Vector(EMBEDDING_DIM))
        return dialect.type_descriptor(JSON())


# --- Géographie -----------------------------------------------------------

class Wilaya(Base):
    __tablename__ = "wilayas"
    code: Mapped[str] = mapped_column(String(4), primary_key=True)
    nom_fr: Mapped[str] = mapped_column(String(100))
    nom_ar: Mapped[str | None] = mapped_column(String(100))
    active: Mapped[bool] = mapped_column(Boolean, default=False)  # F23 : activation par configuration
    # Centre et cadre de la carte (sud, ouest, nord, est) : la carte s'ouvre sur la wilaya de l'utilisateur
    lat: Mapped[float | None] = mapped_column(Float)
    lng: Mapped[float | None] = mapped_column(Float)
    bbox: Mapped[list | None] = mapped_column(JSON)


class Commune(Base):
    __tablename__ = "communes"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(8), unique=True)
    wilaya_code: Mapped[str] = mapped_column(ForeignKey("wilayas.code"), index=True)
    nom_fr: Mapped[str] = mapped_column(String(100))
    nom_ar: Mapped[str | None] = mapped_column(String(100))
    lat: Mapped[float | None] = mapped_column(Float)
    lng: Mapped[float | None] = mapped_column(Float)


# --- Comptes --------------------------------------------------------------

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    phone: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    # Connexion par mot de passe (27/11/2026, SMS payants) : scrypt salé, jamais le mot de passe lui-même
    password_hash: Mapped[str | None] = mapped_column(String(200))
    role: Mapped[str] = mapped_column(String(20), default="driver")  # driver|mechanic|shop_owner|admin
    name: Mapped[str | None] = mapped_column(String(120))   # « Prénom Nom », gardé pour l'affichage et les magasins
    # Compte client (27/11/2026) : prénom, nom et téléphone obligatoires pour un compte complet ; le reste facultatif
    first_name: Mapped[str | None] = mapped_column(String(60))
    last_name: Mapped[str | None] = mapped_column(String(60))
    email: Mapped[str | None] = mapped_column(String(160))
    commune_id: Mapped[int | None] = mapped_column(ForeignKey("communes.id"))
    birth_date: Mapped[date | None] = mapped_column(Date)
    lang: Mapped[str] = mapped_column(String(5), default="fr")
    consent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    # Sécurité (04/12/2026, docs/securite.md). Numéro prouvé par un code SMS : seul un numéro prouvé revendique
    # d'office la fiche d'un magasin ou reçoit le rôle d'administrateur en production.
    phone_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Augmenté à chaque changement de mot de passe, « déconnecter tous les appareils » ou suppression du compte :
    # les jetons émis avant ne valent plus rien.
    token_version: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    # Double authentification (TOTP, application d'authentification) : secret chiffré, activée ou non, dernier pas
    # utilisé (un même code ne sert pas deux fois).
    totp_secret: Mapped[str | None] = mapped_column(String(300))
    totp_enabled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    totp_last_step: Mapped[int | None] = mapped_column(Integer)
    # Codes de secours de la double authentification : empreintes seulement, effacées une fois utilisées
    totp_backup_codes: Mapped[list | None] = mapped_column(JSON)


class RevokedToken(Base):
    """Jetons rendus invalides avant leur expiration (déconnexion) ; effacés une fois expirés."""
    __tablename__ = "revoked_tokens"
    jti: Mapped[str] = mapped_column(String(40), primary_key=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)


class SecurityEvent(Base):
    """Journal de sécurité : échecs de connexion, comptes bloqués, accès refusés, limites atteintes, changements de
    rôle ou de double authentification. Jamais d'adresse IP en clair (empreinte), jamais de mot de passe."""
    __tablename__ = "security_events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    kind: Mapped[str] = mapped_column(String(40), index=True)
    client_hash: Mapped[str | None] = mapped_column(String(16))
    user_id: Mapped[int | None] = mapped_column(Integer)
    detail: Mapped[str | None] = mapped_column(String(300))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)


class UserVehicle(Base):
    """Voiture d'un client. Le matricule (normalisé : chiffres seuls) est unique dans toute la base : un matricule
    déjà pris se signale (PlateReport) et l'administrateur le libère, par exemple après une revente."""
    __tablename__ = "user_vehicles"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    plate: Mapped[str] = mapped_column(String(16), unique=True)
    variant_id: Mapped[int | None] = mapped_column(ForeignKey("vehicle_variants.id"))
    year: Mapped[int | None] = mapped_column(Integer)
    label: Mapped[str | None] = mapped_column(String(120))   # voiture absente du référentiel : marque et modèle saisis
    nickname: Mapped[str | None] = mapped_column(String(60))
    mileage_km: Mapped[int | None] = mapped_column(Integer)
    vin: Mapped[str | None] = mapped_column(String(17))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    variant: Mapped[VehicleVariant | None] = relationship()


class VehicleTransfer(Base):
    """Carnet transmis à la revente (migration 0018) : code créé par le vendeur (seule son empreinte est gardée),
    valable 7 jours, accepté par l'acheteur avec le matricule. Voir services/vehicle_transfer.py."""
    __tablename__ = "vehicle_transfers"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_vehicle_id: Mapped[int] = mapped_column(ForeignKey("user_vehicles.id", ondelete="CASCADE"), index=True)
    from_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    code_hash: Mapped[str] = mapped_column(String(64), index=True)
    include_prices: Mapped[bool] = mapped_column(Boolean, default=False)
    status: Mapped[str] = mapped_column(String(20), default="pending")   # pending|accepted|cancelled|expired
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    accepted_by: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    accepted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class MaintenanceVisit(Base):
    """Passage au garage noté dans le carnet d'entretien (migration 0013) : date, kilométrage à ce moment-là, prix
    payé, garage ou magasin, remarque. Il regroupe une ou plusieurs opérations (`MaintenanceRecord`)."""
    __tablename__ = "maintenance_visits"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_vehicle_id: Mapped[int] = mapped_column(ForeignKey("user_vehicles.id", ondelete="CASCADE"), index=True)
    done_on: Mapped[date] = mapped_column(Date)
    km: Mapped[int | None] = mapped_column(Integer)
    price: Mapped[float | None] = mapped_column(Float)      # total payé, en dinars
    place: Mapped[str | None] = mapped_column(String(120))  # garage, mécanicien ou magasin
    note: Mapped[str | None] = mapped_column(String(300))
    # Magasin DALIL où la pièce a été achetée, choisi parmi ceux que le client a contactés (migration 0014)
    shop_id: Mapped[int | None] = mapped_column(ForeignKey("shops.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    records: Mapped[list["MaintenanceRecord"]] = relationship(cascade="all, delete-orphan", back_populates="visit",
                                                             order_by="MaintenanceRecord.id")


class VehicleDocument(Base):
    """Papiers d'une voiture (migration 0014) : contrôle technique et assurance, chacun avec la date où il a été fait
    et la date jusqu'à laquelle il est valable (lue par le client sur le procès-verbal ou l'attestation : DALIL ne
    devine pas la durée). Chaque renouvellement est une nouvelle ligne : le plus récent fait foi."""
    __tablename__ = "vehicle_documents"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_vehicle_id: Mapped[int] = mapped_column(ForeignKey("user_vehicles.id", ondelete="CASCADE"), index=True)
    kind: Mapped[str] = mapped_column(String(20))            # controle|assurance
    done_on: Mapped[date | None] = mapped_column(Date)
    valid_until: Mapped[date] = mapped_column(Date)
    provider: Mapped[str | None] = mapped_column(String(120))  # centre de contrôle, compagnie d'assurance
    price: Mapped[float | None] = mapped_column(Float)
    note: Mapped[str | None] = mapped_column(String(300))   # formule d'assurance, observations du contrôle...
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class FuelFill(Base):
    """Plein noté par le client (migration 0021) : date, kilométrage au compteur, litres, prix payé, plein complet ou
    non. La consommation se calcule entre deux pleins complets (services/fuel.py)."""
    __tablename__ = "fuel_fills"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_vehicle_id: Mapped[int] = mapped_column(ForeignKey("user_vehicles.id", ondelete="CASCADE"), index=True)
    done_on: Mapped[date] = mapped_column(Date)
    km: Mapped[int] = mapped_column(Integer)
    liters: Mapped[float] = mapped_column(Float)
    price: Mapped[float | None] = mapped_column(Float)      # total payé, en dinars
    full: Mapped[bool] = mapped_column(Boolean, default=True)
    station: Mapped[str | None] = mapped_column(String(120))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class VehicleSoundProfile(Base):
    """Empreinte sonore d'une voiture quand elle va bien (migration 0025), par état (« ralenti » ou « accelere ») :
    empreintes des prises de référence et empreinte moyenne. Aucun enregistrement n'est gardé (services/engine_sound.py)."""
    __tablename__ = "vehicle_sound_profiles"
    __table_args__ = (UniqueConstraint("user_vehicle_id", "state", name="uq_sound_profile_vehicle_state"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_vehicle_id: Mapped[int] = mapped_column(ForeignKey("user_vehicles.id", ondelete="CASCADE"), index=True)
    state: Mapped[str] = mapped_column(String(12))
    takes: Mapped[list] = mapped_column(JSON, default=list)
    profile: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class VehicleSoundCheck(Base):
    """Comparaison d'une nouvelle prise à l'empreinte de référence : score, verdict et zones qui ont changé."""
    __tablename__ = "vehicle_sound_checks"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_vehicle_id: Mapped[int] = mapped_column(ForeignKey("user_vehicles.id", ondelete="CASCADE"), index=True)
    state: Mapped[str] = mapped_column(String(12))
    score: Mapped[float] = mapped_column(Float)
    verdict: Mapped[str] = mapped_column(String(16))
    details: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class MaintenanceRecord(Base):
    """Opération d'entretien notée par le client pour une de ses voitures (« vidange faite à 85 000 km le
    12/11/2026 »). Date et kilométrage recopiés du passage, pour le calcul des échéances."""
    __tablename__ = "maintenance_records"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_vehicle_id: Mapped[int] = mapped_column(ForeignKey("user_vehicles.id", ondelete="CASCADE"), index=True)
    visit_id: Mapped[int | None] = mapped_column(ForeignKey("maintenance_visits.id", ondelete="CASCADE"), index=True)
    item: Mapped[str] = mapped_column(String(40))          # slug de data/seed/maintenance.json, ou « autre »
    label: Mapped[str | None] = mapped_column(String(80))  # « autre » : ce qui a été fait (pneus, amortisseurs...)
    km: Mapped[int | None] = mapped_column(Integer)
    done_on: Mapped[date] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    visit: Mapped[MaintenanceVisit | None] = relationship(back_populates="records")


class MediaBlob(Base):
    """Photo rangée dans la base (DALIL_MEDIA_BACKEND=db, migration 0019) : JPEG déjà nettoyé, nom tiré au hasard."""
    __tablename__ = "media_blobs"
    name: Mapped[str] = mapped_column(String(40), primary_key=True)
    kind: Mapped[str] = mapped_column(String(20))
    data: Mapped[bytes] = mapped_column(LargeBinary)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class PriceWatch(Base):
    """Pièce dont le client suit le prix (migration 0016) : alerte quand le prix le plus bas des catalogues passe sous
    le prix de référence (celui du jour du suivi, puis celui que le client a vu en dernier)."""
    __tablename__ = "price_watches"
    __table_args__ = (UniqueConstraint("user_id", "category_id", name="uq_price_watch_user_category"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("part_categories.id"))
    variant_id: Mapped[int | None] = mapped_column(ForeignKey("vehicle_variants.id"))
    reference_price: Mapped[float | None] = mapped_column(Float)   # None : aucun prix au moment du suivi
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class PlateReport(Base):
    """Signalement « ce matricule est le mien mais il est déjà enregistré » ; traité par l'administrateur."""
    __tablename__ = "plate_reports"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    plate: Mapped[str] = mapped_column(String(16), index=True)
    reporter_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    message: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), default="open")   # open|released|rejected
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class PushSubscription(Base):
    """Téléphone (ou navigateur) d'un client qui accepte les notifications de DALIL (migration 0024). L'adresse
    d'envoi et ses clés viennent du navigateur ; elles sont supprimées quand le service d'envoi les refuse."""
    __tablename__ = "push_subscriptions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    endpoint: Mapped[str] = mapped_column(String(600), unique=True)
    p256dh: Mapped[str] = mapped_column(String(200))
    auth: Mapped[str] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    last_ok_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class NotificationSent(Base):
    """Rappel déjà envoyé (« papiers:12:j7 », « prix:4:3500 ») : chaque rappel part une seule fois par client."""
    __tablename__ = "notifications_sent"
    __table_args__ = (UniqueConstraint("user_id", "key", name="uq_notification_user_key"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    key: Mapped[str] = mapped_column(String(120))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class OtpCode(Base):
    __tablename__ = "otp_codes"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    phone: Mapped[str] = mapped_column(String(20), index=True)
    code_hash: Mapped[str] = mapped_column(String(128))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    used: Mapped[bool] = mapped_column(Boolean, default=False)


class AdminAction(Base):
    """Journal des actions administrateur (section 10, sécurité)."""
    __tablename__ = "admin_actions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    action: Mapped[str] = mapped_column(String(60))
    target: Mapped[str | None] = mapped_column(String(120))
    details: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


# --- Véhicules ------------------------------------------------------------

class Brand(Base):
    __tablename__ = "brands"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(60), unique=True)
    country: Mapped[str | None] = mapped_column(String(40))
    priority: Mapped[int] = mapped_column(Integer, default=0)
    models: Mapped[list[Model]] = relationship(back_populates="brand")


class Model(Base):
    __tablename__ = "models"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    brand_id: Mapped[int] = mapped_column(ForeignKey("brands.id"), index=True)
    name: Mapped[str] = mapped_column(String(80))
    pilot: Mapped[bool] = mapped_column(Boolean, default=False)  # pilote de référence exacte (F14)
    # Ordre d'affichage : nombre d'annonces Ouedkniss du modèle (data/market/ouedkniss_modeles.json)
    priority: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    brand: Mapped[Brand] = relationship(back_populates="models")
    variants: Mapped[list[VehicleVariant]] = relationship(back_populates="model")
    __table_args__ = (UniqueConstraint("brand_id", "name"),)


class VehicleVariant(Base):
    __tablename__ = "vehicle_variants"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    model_id: Mapped[int] = mapped_column(ForeignKey("models.id"), index=True)
    year_from: Mapped[int] = mapped_column(Integer)
    year_to: Mapped[int | None] = mapped_column(Integer)
    engine: Mapped[str] = mapped_column(String(60))
    fuel: Mapped[str] = mapped_column(String(20))  # essence|diesel|gpl|hybride|electrique
    model: Mapped[Model] = relationship(back_populates="variants")


# --- Pièces ---------------------------------------------------------------

class PartCategory(Base):
    __tablename__ = "part_categories"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(80), unique=True)
    parent_id: Mapped[int | None] = mapped_column(ForeignKey("part_categories.id"), index=True)
    name_fr: Mapped[str] = mapped_column(String(120))
    name_ar: Mapped[str | None] = mapped_column(String(120))
    synonyms: Mapped[list] = mapped_column(JSON, default=list)
    pilot: Mapped[bool] = mapped_column(Boolean, default=False)


class PartReference(Base):
    """Références exactes (F14), toujours lues dans cette table, jamais générées."""
    __tablename__ = "part_references"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("part_categories.id"), index=True)
    variant_id: Mapped[int] = mapped_column(ForeignKey("vehicle_variants.id"), index=True)
    oem_ref: Mapped[str] = mapped_column(String(60), index=True)
    part_brand: Mapped[str | None] = mapped_column(String(60))
    source: Mapped[str] = mapped_column(String(40))  # magasin|catalogue|terrain
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


# --- Magasins -------------------------------------------------------------

class Shop(Base):
    __tablename__ = "shops"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(160))
    phone: Mapped[str | None] = mapped_column(String(20), index=True, unique=True)   # unique depuis le 27/11/2026
    whatsapp: Mapped[str | None] = mapped_column(String(20))
    commune_id: Mapped[int | None] = mapped_column(ForeignKey("communes.id"))
    lat: Mapped[float | None] = mapped_column(Float)
    lng: Mapped[float | None] = mapped_column(Float)
    address: Mapped[str | None] = mapped_column(String(255))
    landmark: Mapped[str | None] = mapped_column(String(200))   # repère : « en face de la mosquée El Feth »
    hours: Mapped[str | None] = mapped_column(String(255))     # texte affiché (tiré de `opening` s'il existe)
    # Horaires structurés : {"days": [5, 6, 0, 1, 2, 3], "from": "08:00", "to": "18:00", "break": ["12:00", "13:30"]}
    # (jours de la semaine de Python : lundi = 0 ... dimanche = 6), pour « ouvert maintenant »
    opening: Mapped[dict | None] = mapped_column(JSON)
    closed_until: Mapped[date | None] = mapped_column(Date)    # « fermé exceptionnellement » jusqu'à cette date incluse
    closed_note: Mapped[str | None] = mapped_column(String(120))
    reject_reason: Mapped[str | None] = mapped_column(String(255))
    shop_type: Mapped[str] = mapped_column(String(20), default="pieces")  # pieces|casse|pneus|garage
    # Garage : spécialités (services/garages.py, migration 0017), pour le proposer après un diagnostic
    specialties: Mapped[list | None] = mapped_column(JSON)
    parts_origin: Mapped[list] = mapped_column(JSON, default=list)  # origine|adaptable|occasion
    sale_mode: Mapped[str | None] = mapped_column(String(20))  # gros|detail|les_deux
    photo_url: Mapped[str | None] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(20), default="draft", index=True)  # draft|verified|claimed|rejected
    source: Mapped[str] = mapped_column(String(20), default="terrain")  # terrain|osm|declared
    osm_id: Mapped[str | None] = mapped_column(String(40), unique=True)
    surveyor: Mapped[str | None] = mapped_column(String(80))
    visited_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    owner_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)  # données fictives clairement marquées
    survey: Mapped[dict | None] = mapped_column(JSON)  # réponses étude de marché (section 14)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    brands: Mapped[list[ShopBrand]] = relationship(cascade="all, delete-orphan")
    categories: Mapped[list[ShopCategory]] = relationship(cascade="all, delete-orphan")
    commune: Mapped[Commune | None] = relationship()


class ShopClaim(Base):
    """Revendication d'une fiche créée par l'équipe par un compte dont le numéro n'est pas celui de la fiche :
    l'administrateur appelle le magasin avant de l'accepter (sinon n'importe qui pourrait prendre une fiche)."""
    __tablename__ = "shop_claims"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    shop_id: Mapped[int] = mapped_column(ForeignKey("shops.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    status: Mapped[str] = mapped_column(String(20), default="pending")   # pending|accepted|rejected
    reason: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class ShopMember(Base):
    """Employé d'un magasin (plan côté magasin, phase 3). Le gérant est `shops.owner_user_id` ; lui seul ajoute,
    règle les accès (`permissions`), suspend ou retire un employé. L'équipe DALIL n'a aucun écran pour cela."""
    __tablename__ = "shop_members"
    __table_args__ = (UniqueConstraint("shop_id", "user_id", name="uq_shop_members"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    shop_id: Mapped[int] = mapped_column(ForeignKey("shops.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    permissions: Mapped[list] = mapped_column(JSON, default=list)
    status: Mapped[str] = mapped_column(String(20), default="active")   # active|suspended
    added_by: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class ShopActivity(Base):
    """Journal du magasin, lu par le gérant : qui a répondu à une demande, modifié un prix, ajouté un produit..."""
    __tablename__ = "shop_activity"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    shop_id: Mapped[int] = mapped_column(ForeignKey("shops.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    action: Mapped[str] = mapped_column(String(40))
    target: Mapped[str | None] = mapped_column(String(200))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)


class ShopEvent(Base):
    """Statistiques du magasin (phase 4) : apparition dans un classement, fiche ouverte. Sans donnée personnelle :
    l'empreinte du client (HMAC de l'adresse IP) sert seulement à compter une fois par client et par jour."""
    __tablename__ = "shop_events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    shop_id: Mapped[int] = mapped_column(ForeignKey("shops.id", ondelete="CASCADE"), index=True)
    kind: Mapped[str] = mapped_column(String(20))   # impression|view
    client_hash: Mapped[str | None] = mapped_column(String(16))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)


class SearchEvent(Base):
    """Pièce cherchée par un client (« ce que cherchent les clients près de chez vous ») : famille, marque du
    véhicule, position arrondie à 0,01 degré (environ 1 km) si le client l'a donnée. Rien d'autre."""
    __tablename__ = "search_events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("part_categories.id"), index=True)
    brand_id: Mapped[int | None] = mapped_column(ForeignKey("brands.id"))
    lat: Mapped[float | None] = mapped_column(Float)
    lng: Mapped[float | None] = mapped_column(Float)
    # Magasins à moins de 10 km dont le catalogue proposait la pièce (en stock, avec un prix) au moment de la
    # recherche (migration 0023) : 0 = demande sans offre. Vide pour les recherches plus anciennes.
    offers: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)


class ShopBrand(Base):
    __tablename__ = "shop_brands"
    shop_id: Mapped[int] = mapped_column(ForeignKey("shops.id", ondelete="CASCADE"), primary_key=True)
    brand_id: Mapped[int] = mapped_column(ForeignKey("brands.id"), primary_key=True)
    source: Mapped[str] = mapped_column(String(20), default="declared")  # terrain|declared|observed
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=utcnow)


class ShopCategory(Base):
    __tablename__ = "shop_categories"
    shop_id: Mapped[int] = mapped_column(ForeignKey("shops.id", ondelete="CASCADE"), primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("part_categories.id"), primary_key=True)
    source: Mapped[str] = mapped_column(String(20), default="declared")
    confidence: Mapped[float] = mapped_column(Float, default=1.0)
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=utcnow)


class Product(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    shop_id: Mapped[int] = mapped_column(ForeignKey("shops.id", ondelete="CASCADE"), index=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("part_categories.id"), index=True)
    title: Mapped[str] = mapped_column(String(200))
    oem_ref: Mapped[str | None] = mapped_column(String(60), index=True)
    part_brand: Mapped[str | None] = mapped_column(String(60))
    condition: Mapped[str] = mapped_column(String(20), default="neuf")  # neuf|adaptable|occasion
    price: Mapped[float | None] = mapped_column(Float)
    in_stock: Mapped[bool] = mapped_column(Boolean, default=True)
    photo_url: Mapped[str | None] = mapped_column(String(255))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
    # Dernière fois que le magasin a confirmé le prix et le stock (« prix confirmé il y a N jours »)
    price_confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=utcnow)
    fitments: Mapped[list[ProductFitment]] = relationship(cascade="all, delete-orphan")


class PartHold(Base):
    """Pièce mise de côté (migration 0022) : le client demande à un magasin de lui garder un produit de son catalogue
    jusqu'à une heure donnée ; le magasin confirme ou refuse, puis note « retirée » ou « pas venu ». Le magasin voit
    le prénom du client et un code de retrait à 4 chiffres, jamais son numéro (services/part_holds.py)."""
    __tablename__ = "part_holds"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    shop_id: Mapped[int] = mapped_column(ForeignKey("shops.id", ondelete="CASCADE"), index=True)
    product_id: Mapped[int | None] = mapped_column(ForeignKey("products.id", ondelete="SET NULL"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(200))           # recopié du produit : la ligne survit à son retrait
    price: Mapped[float | None] = mapped_column(Float)        # prix affiché au moment de la demande
    code: Mapped[str] = mapped_column(String(4))
    until: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # pending|confirmed|refused|cancelled|collected|no_show|expired
    status: Mapped[str] = mapped_column(String(20), default="pending", index=True)
    answered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class PricePoint(Base):
    """Historique des prix (28/11/2026) : une ligne à chaque prix fixé ou changé dans un catalogue, et une ligne sans
    prix quand le produit est retiré ou n'a plus de prix. Écrite automatiquement (services/price_history.py)."""
    __tablename__ = "price_points"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    product_id: Mapped[int] = mapped_column(Integer, index=True)   # sans clé étrangère : la ligne survit au produit
    shop_id: Mapped[int] = mapped_column(ForeignKey("shops.id", ondelete="CASCADE"), index=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("part_categories.id"), index=True)
    condition: Mapped[str] = mapped_column(String(20), default="neuf")
    price: Mapped[float | None] = mapped_column(Float)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)


class ProductFitment(Base):
    __tablename__ = "product_fitments"
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), primary_key=True)
    variant_id: Mapped[int] = mapped_column(ForeignKey("vehicle_variants.id"), primary_key=True)


# --- Connaissances de diagnostic -----------------------------------------

class Fault(Base):
    __tablename__ = "faults"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(80), unique=True)
    name_fr: Mapped[str] = mapped_column(String(160))
    system: Mapped[str] = mapped_column(String(40))  # freinage|moteur|allumage|...
    severity: Mapped[str] = mapped_column(String(20))  # faible|moyenne|haute|critique
    description: Mapped[str | None] = mapped_column(Text)
    do_not_drive: Mapped[bool] = mapped_column(Boolean, default=False)
    fuel: Mapped[str | None] = mapped_column(String(20))  # restreint la panne à un carburant
    parts: Mapped[list[FaultPart]] = relationship(cascade="all, delete-orphan")


class FaultPart(Base):
    __tablename__ = "fault_parts"
    fault_id: Mapped[int] = mapped_column(ForeignKey("faults.id", ondelete="CASCADE"), primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("part_categories.id"), primary_key=True)
    weight: Mapped[float] = mapped_column(Float, default=1.0)


class DtcCode(Base):
    __tablename__ = "dtc_codes"
    code: Mapped[str] = mapped_column(String(8), primary_key=True)
    title_fr: Mapped[str] = mapped_column(String(255))
    title_en: Mapped[str | None] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)
    causes: Mapped[list] = mapped_column(JSON, default=list)
    symptoms: Mapped[list] = mapped_column(JSON, default=list)
    source: Mapped[str] = mapped_column(String(40), default="dalil-seed")


class DtcPart(Base):
    __tablename__ = "dtc_parts"
    code: Mapped[str] = mapped_column(ForeignKey("dtc_codes.code", ondelete="CASCADE"), primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("part_categories.id"), primary_key=True)
    weight: Mapped[float] = mapped_column(Float, default=1.0)


class KnowledgeChunk(Base):
    __tablename__ = "knowledge_chunks"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source: Mapped[str] = mapped_column(String(60), index=True)
    lang: Mapped[str] = mapped_column(String(5), default="fr")
    text: Mapped[str] = mapped_column(Text)
    text_original: Mapped[str | None] = mapped_column(Text)
    embedding: Mapped[list | None] = mapped_column(Embedding)
    meta: Mapped[dict | None] = mapped_column("metadata", JSON)
    license: Mapped[str] = mapped_column(String(60), nullable=False)  # obligatoire (section 8)


# --- Traces d'usage -------------------------------------------------------

class DiagnosisSession(Base):
    __tablename__ = "diagnosis_sessions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    variant_id: Mapped[int | None] = mapped_column(ForeignKey("vehicle_variants.id"))
    # Voiture du compte client concernée (historique par voiture) ; vidé si la voiture est retirée du compte
    user_vehicle_id: Mapped[int | None] = mapped_column(ForeignKey("user_vehicles.id", ondelete="SET NULL"))
    # Voiture d'un client chez un mécanicien (compte mécanicien, migration 0031)
    mechanic_job_id: Mapped[int | None] = mapped_column(ForeignKey("mechanic_jobs.id", ondelete="SET NULL"), index=True)
    input_text: Mapped[str] = mapped_column(Text)
    lang: Mapped[str] = mapped_column(String(5), default="fr")
    dtc_codes: Mapped[list] = mapped_column(JSON, default=list)
    answers: Mapped[dict] = mapped_column(JSON, default=dict)
    # Voyants touchés sur l'accueil ({"id", "state"}) : rejoués avec la session (questions, affinage)
    warning_lights: Mapped[list | None] = mapped_column(JSON, default=list)
    # Bruit du moteur enregistré sur l'accueil ({"type", "p"}, services/diagnosis/sounds.py), rejoué de même
    engine_sound: Mapped[list | None] = mapped_column(JSON, default=list)
    result_json: Mapped[dict | None] = mapped_column(JSON)
    retrieved_chunk_ids: Mapped[list] = mapped_column(JSON, default=list)
    model_version: Mapped[str] = mapped_column(String(60))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    # Jeton remis à l'auteur du diagnostic : sans lui (ni le compte auteur), la session ne se lit ni ne se modifie
    access_token: Mapped[str | None] = mapped_column(String(40))


class PartRequest(Base):
    __tablename__ = "part_requests"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[int | None] = mapped_column(ForeignKey("diagnosis_sessions.id"))
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    variant_id: Mapped[int | None] = mapped_column(ForeignKey("vehicle_variants.id"))
    category_id: Mapped[int] = mapped_column(ForeignKey("part_categories.id"))
    status: Mapped[str] = mapped_column(String(20), default="open")  # open|answered|closed
    # Demande d'un mécanicien pour la voiture d'un client : les magasins voient le nom de son garage (migration 0031)
    mechanic_job_id: Mapped[int | None] = mapped_column(ForeignKey("mechanic_jobs.id", ondelete="SET NULL"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    # Jeton secret pour suivre la demande sans compte (les identifiants se suivent : ils ne suffisent pas)
    token: Mapped[str | None] = mapped_column(String(32))
    seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))   # dernière lecture des réponses par le client
    # Photo de la pièce usée ou de son étiquette, vue par les magasins (migration 0015 ; JPEG nettoyé, nom au hasard)
    photo_url: Mapped[str | None] = mapped_column(String(255))


class RequestResponse(Base):
    __tablename__ = "request_responses"
    request_id: Mapped[int] = mapped_column(ForeignKey("part_requests.id", ondelete="CASCADE"), primary_key=True)
    shop_id: Mapped[int] = mapped_column(ForeignKey("shops.id", ondelete="CASCADE"), primary_key=True)
    available: Mapped[bool | None] = mapped_column(Boolean)  # None = notifié, pas encore répondu
    price: Mapped[float | None] = mapped_column(Float)
    notified_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    responded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class ContactEvent(Base):
    __tablename__ = "contact_events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[int | None] = mapped_column(ForeignKey("diagnosis_sessions.id"))
    shop_id: Mapped[int] = mapped_column(ForeignKey("shops.id", ondelete="CASCADE"), index=True)
    category_id: Mapped[int | None] = mapped_column(ForeignKey("part_categories.id"))
    variant_id: Mapped[int | None] = mapped_column(ForeignKey("vehicle_variants.id"))
    channel: Mapped[str] = mapped_column(String(20))  # call|whatsapp|directions (itinéraire Google Maps)
    # Empreinte du client (HMAC de l'adresse IP) : un « pièce trouvée » n'est un avis vérifié que si le même client a
    # d'abord contacté le magasin (migration 0012 ; vide pour les contacts plus anciens).
    client_hash: Mapped[str | None] = mapped_column(String(16), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class VehicleRequest(Base):
    """« Mon véhicule n'est pas dans la liste » : ce que l'utilisateur a saisi, pour savoir quoi ajouter au référentiel."""
    __tablename__ = "vehicle_requests"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    brand: Mapped[str] = mapped_column(String(60))
    model: Mapped[str] = mapped_column(String(80))
    year: Mapped[int | None] = mapped_column(Integer)
    engine: Mapped[str | None] = mapped_column(String(60))
    client_hash: Mapped[str | None] = mapped_column(String(16))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Feedback(Base):
    __tablename__ = "feedback"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[int | None] = mapped_column(ForeignKey("diagnosis_sessions.id"))
    shop_id: Mapped[int | None] = mapped_column(ForeignKey("shops.id", ondelete="CASCADE"), index=True)
    category_id: Mapped[int | None] = mapped_column(ForeignKey("part_categories.id"))
    part_found: Mapped[bool | None] = mapped_column(Boolean)
    diagnosis_correct: Mapped[bool | None] = mapped_column(Boolean)
    comment: Mapped[str | None] = mapped_column(Text)
    # Empreinte du client (HMAC de l'adresse IP, jamais l'adresse) : un « pièce trouvée » compte une fois par client
    # et par jour dans le score (section 6.4), pour qu'un magasin ne puisse pas gonfler le sien.
    client_hash: Mapped[str | None] = mapped_column(String(16), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class MechanicJob(Base):
    """Voiture d'un client chez un mécanicien (compte mécanicien, 05/12/2026) : matricule, modèle, panne, état.
    Le mécanicien note le prénom du client seulement, jamais son numéro (décision du 05/12/2026). Diagnostics et
    demandes de pièces faits pour cette voiture s'y rattachent : c'est son historique, qu'il relance en un clic."""
    __tablename__ = "mechanic_jobs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    mechanic_user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    plate: Mapped[str | None] = mapped_column(String(20))         # matricule normalisé (chiffres), facultatif
    variant_id: Mapped[int | None] = mapped_column(ForeignKey("vehicle_variants.id"))
    label: Mapped[str | None] = mapped_column(String(120))        # modèle tapé si absent du référentiel
    client_first_name: Mapped[str | None] = mapped_column(String(60))
    problem: Mapped[str | None] = mapped_column(String(500))
    mileage_km: Mapped[int | None] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(10), default="open", index=True)   # open|done
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
    done_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class SecondOpinion(Base):
    """Deuxième avis d'un mécanicien sur un diagnostic (05/12/2026).

    Le client (avec un compte) envoie son diagnostic ; les mécaniciens de sa wilaya le voient sans rien savoir de lui
    (ni nom, ni numéro : le texte, la voiture, les codes, les voyants, le bruit et les causes proposées par DALIL). Le
    premier qui répond confirme la première cause ou nomme une autre panne ou pièce. Chaque réponse devient un vrai
    exemple candidat pour l'entraînement (`python -m app.export_retours`), à relire comme les autres : le mécanicien
    n'a pas vu la voiture."""
    __tablename__ = "second_opinions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("diagnosis_sessions.id", ondelete="CASCADE"), unique=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    wilaya_code: Mapped[str | None] = mapped_column(ForeignKey("wilayas.code"), index=True)
    question: Mapped[str | None] = mapped_column(String(300))
    status: Mapped[str] = mapped_column(String(10), default="open", index=True)   # open|answered|cancelled
    mechanic_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)
    verdict: Mapped[str | None] = mapped_column(String(10))                       # confirm|other|unsure
    fault_id: Mapped[int | None] = mapped_column(ForeignKey("faults.id"))
    category_id: Mapped[int | None] = mapped_column(ForeignKey("part_categories.id"))
    note: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    answered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))   # réponse lue par le client


class ShopRating(Base):
    """Note en étoiles (1 à 5) et avis d'un client sur un magasin, une casse ou un garage (05/12/2026).

    Un avis par compte et par magasin, modifiable. « Avis vérifié » : le client avait vraiment eu affaire au magasin
    (appel ou WhatsApp depuis DALIL, réponse à une de ses demandes, pièce mise de côté, passage noté au carnet).
    `welcome` : accueil du vendeur (facultatif) ; jamais de note d'un employé nommé (loi 18-07). Le gérant répond une
    fois et peut signaler un avis ; l'administrateur masque un avis injurieux (il reste en base, hors de la fiche)."""
    __tablename__ = "shop_ratings"
    __table_args__ = (UniqueConstraint("shop_id", "user_id", name="uq_shop_rating_user"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    shop_id: Mapped[int] = mapped_column(ForeignKey("shops.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    stars: Mapped[int] = mapped_column(Integer)
    welcome: Mapped[int | None] = mapped_column(Integer)
    comment: Mapped[str | None] = mapped_column(Text)
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    reply: Mapped[str | None] = mapped_column(Text)
    reply_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    reported_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    report_reason: Mapped[str | None] = mapped_column(String(300))
    hidden_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    hidden_reason: Mapped[str | None] = mapped_column(String(300))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


# Historique des prix : écouteur de la session, enregistré dès que les modèles sont chargés (API, seed, scripts, tests)
from .services import price_history as _price_history  # noqa: E402,F401
