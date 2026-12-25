"""Compte mécanicien (05/12/2026) : les voitures de ses clients, leur historique (diagnostics, demandes de pièces)
et son garage. Le mécanicien note le prénom du client seulement, jamais son numéro (décision du 05/12/2026).
Son garage est une fiche « garage » de l'espace magasin (spécialités, horaires, avis) : rien n'est dupliqué ici."""
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import (DiagnosisSession, MechanicJob, PartCategory, PartRequest, RequestResponse, Shop, User,
                      VehicleVariant)
from ..schemas import format_plate, normalize_plate
from ..security import current_user
from ..services import shop_team as team
from ..services.recommendation import RECOMMENDABLE_STATUSES

router = APIRouter(prefix="/mechanic")
STATUSES = ("open", "done")


class JobIn(BaseModel):
    plate: str | None = Field(None, max_length=24)
    variant_id: int | None = None
    label: str | None = Field(None, max_length=120)
    client_first_name: str | None = Field(None, max_length=60)
    problem: str | None = Field(None, max_length=500)
    mileage_km: int | None = Field(None, ge=0, le=3_000_000)

    @field_validator("plate")
    @classmethod
    def _plate(cls, v):
        return normalize_plate(v) if v and v.strip() else None

    @field_validator("label", "client_first_name", "problem")
    @classmethod
    def _strip(cls, v):
        return " ".join(v.split()) or None if v else None


class JobPatch(JobIn):
    status: str | None = Field(None, pattern="^(open|done)$")


def mechanic(user: User = Depends(current_user)) -> User:
    if user.role not in ("mechanic", "admin"):
        raise HTTPException(403, "Réservé aux comptes mécanicien")
    return user


def _job(db: Session, job_id: int, user: User) -> MechanicJob:
    job = db.get(MechanicJob, job_id)
    if not job or job.mechanic_user_id != user.id:
        raise HTTPException(404, "Voiture inconnue")
    return job


def owned_job(db: Session, job_id: int | None, user: User | None) -> MechanicJob | None:
    """Voiture de client citée par un diagnostic ou une demande de pièce : seulement celle du mécanicien connecté."""
    if job_id is None:
        return None
    job = db.get(MechanicJob, job_id)
    if not user or not job or job.mechanic_user_id != user.id:
        raise HTTPException(404, "Voiture inconnue")
    return job


def garage_of(db: Session, user_id: int) -> Shop | None:
    """Garage du mécanicien (fiche « garage » qu'il gère ou où il travaille), pour le nommer auprès des magasins."""
    user = db.get(User, user_id)
    if not user:
        return None
    return next((s for s, _, _ in team.my_shops(db, user) if s.shop_type == "garage"), None)


def verified_garage(db: Session, user_id: int) -> Shop | None:
    """Garage du mécanicien vérifié par l'équipe DALIL : la seule preuve que ce compte est bien celui d'un mécanicien."""
    user = db.get(User, user_id)
    return next((s for s, _, _ in team.my_shops(db, user) if s.shop_type == "garage"
                 and s.status in RECOMMENDABLE_STATUSES), None) if user else None


def verified_mechanic(db: Session = Depends(get_db), user: User = Depends(mechanic)) -> User:
    if user.role != "admin" and verified_garage(db, user.id) is None:
        raise HTTPException(403, detail={"code": "garage_not_verified",
                                         "message": "Pour donner un avis, votre garage doit être vérifié par l'équipe DALIL."})
    return user


def vehicle_text(db: Session, job: MechanicJob) -> str | None:
    v = db.get(VehicleVariant, job.variant_id) if job.variant_id else None
    if v:
        engine = "" if v.engine == "Autre motorisation" else f" {v.engine}"
        return f"{v.model.brand.name} {v.model.name}{engine}"
    return job.label


def _date(d: datetime | None) -> str | None:
    return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).isoformat() if d else None


def job_out(db: Session, job: MechanicJob, counts: bool = True) -> dict:
    out = {"id": job.id, "plate": format_plate(job.plate) if job.plate else None, "variant_id": job.variant_id,
           "label": job.label, "vehicle": vehicle_text(db, job), "client_first_name": job.client_first_name,
           "problem": job.problem, "mileage_km": job.mileage_km, "status": job.status,
           "created_at": _date(job.created_at), "updated_at": _date(job.updated_at), "done_at": _date(job.done_at)}
    if counts:
        last = db.scalar(select(DiagnosisSession.id).where(DiagnosisSession.mechanic_job_id == job.id)
                         .order_by(DiagnosisSession.id.desc()).limit(1))
        out["diagnoses"] = db.scalar(select(func.count()).select_from(DiagnosisSession)
                                     .where(DiagnosisSession.mechanic_job_id == job.id)) or 0
        out["requests"] = db.scalar(select(func.count()).select_from(PartRequest)
                                    .where(PartRequest.mechanic_job_id == job.id)) or 0
        out["last_diagnosis_id"] = last
    return out


def _fill(db: Session, job: MechanicJob, body: JobIn) -> None:
    data = body.model_dump(exclude_unset=True, exclude={"status"})
    if data.get("variant_id") is not None and not db.get(VehicleVariant, data["variant_id"]):
        raise HTTPException(422, "Véhicule inconnu")
    for k, v in data.items():
        setattr(job, k, v)


@router.get("/jobs")
def jobs_list(status: str = Query("all", pattern="^(open|done|all)$"), db: Session = Depends(get_db),
              user: User = Depends(mechanic)):
    """Voitures des clients : en cours d'abord, puis les plus récemment modifiées."""
    query = select(MechanicJob).where(MechanicJob.mechanic_user_id == user.id)
    if status != "all":
        query = query.where(MechanicJob.status == status)
    rows = db.scalars(query.order_by(MechanicJob.status.desc(), MechanicJob.updated_at.desc()).limit(300))
    return [job_out(db, j) for j in rows]


@router.post("/jobs", status_code=201)
def job_create(body: JobIn, db: Session = Depends(get_db), user: User = Depends(mechanic)):
    if not (body.plate or body.variant_id or body.label):
        raise HTTPException(422, "Indiquez le matricule ou le modèle de la voiture")
    if db.scalar(select(func.count()).select_from(MechanicJob).where(
            MechanicJob.mechanic_user_id == user.id, MechanicJob.status == "open")) >= 300:
        raise HTTPException(429, "Trop de voitures en cours : terminez-en quelques-unes")
    job = MechanicJob(mechanic_user_id=user.id)
    _fill(db, job, body)
    db.add(job)
    db.commit()
    return job_out(db, job)


@router.get("/jobs/{job_id}")
def job_get(job_id: int, db: Session = Depends(get_db), user: User = Depends(mechanic)):
    """Une voiture et son historique : diagnostics (cause la plus probable) et demandes de pièces (réponses)."""
    job = _job(db, job_id, user)
    diagnoses = []
    for s in db.scalars(select(DiagnosisSession).where(DiagnosisSession.mechanic_job_id == job.id)
                        .order_by(DiagnosisSession.id.desc()).limit(50)):
        causes = (s.result_json or {}).get("causes") or []
        top = causes[0] if causes else None
        diagnoses.append({"id": s.id, "date": _date(s.created_at), "text": (s.input_text or "")[:160],
                          "cause": top.get("name") if top else None,
                          "part": (top.get("part") or {}).get("name") if top and isinstance(top.get("part"), dict) else None})
    requests = []
    for r in db.scalars(select(PartRequest).where(PartRequest.mechanic_job_id == job.id)
                        .order_by(PartRequest.id.desc()).limit(50)):
        cat = db.get(PartCategory, r.category_id)
        answers = []
        for rr in db.scalars(select(RequestResponse).where(RequestResponse.request_id == r.id,
                                                           RequestResponse.responded_at.is_not(None))):
            shop = db.get(Shop, rr.shop_id)
            answers.append({"shop_id": rr.shop_id, "shop": shop.name if shop else None, "available": rr.available,
                            "price": rr.price})
        requests.append({"id": r.id, "date": _date(r.created_at), "part": cat.name_fr if cat else None,
                         "category_id": r.category_id, "status": r.status, "answers": answers})
    return {**job_out(db, job), "history": {"diagnoses": diagnoses, "requests": requests}}


@router.patch("/jobs/{job_id}")
def job_patch(job_id: int, body: JobPatch, db: Session = Depends(get_db), user: User = Depends(mechanic)):
    job = _job(db, job_id, user)
    _fill(db, job, body)
    if body.status and body.status != job.status:
        job.status = body.status
        job.done_at = datetime.now(timezone.utc) if body.status == "done" else None
    job.updated_at = datetime.now(timezone.utc)
    db.commit()
    return job_out(db, job)


@router.delete("/jobs/{job_id}", status_code=204)
def job_delete(job_id: int, db: Session = Depends(get_db), user: User = Depends(mechanic)):
    """Voiture retirée : ses diagnostics et demandes restent (anonymes pour elle), le lien est effacé."""
    job = _job(db, job_id, user)
    for model in (DiagnosisSession, PartRequest):
        for row in db.scalars(select(model).where(model.mechanic_job_id == job.id)):
            row.mechanic_job_id = None
    db.delete(job)
    db.commit()


@router.get("/garage")
def my_garage(db: Session = Depends(get_db), user: User = Depends(mechanic)):
    """Garage du mécanicien (fiche de l'espace magasin), ou rien s'il ne l'a pas encore inscrit."""
    g = garage_of(db, user.id)
    return {"garage": {"id": g.id, "name": g.name, "status": g.status} if g else None}
