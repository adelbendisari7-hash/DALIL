"""Son du moteur d'une voiture du client : empreinte de référence (voiture en bon état), puis contrôles.

    GET    /me/vehicles/{id}/sound                       état des deux empreintes et derniers contrôles
    POST   /me/vehicles/{id}/sound/reference?state=...   ajoute une prise de référence (WAV, 2 à 5 prises)
    DELETE /me/vehicles/{id}/sound/reference?state=...   recommence l'empreinte
    POST   /me/vehicles/{id}/sound/check?state=...       compare une nouvelle prise à l'empreinte

Les enregistrements ne sont jamais gardés : seule leur empreinte chiffrée l'est (services/engine_sound.py).
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import User, UserVehicle, VehicleSoundCheck, VehicleSoundProfile, utcnow
from ..security import current_user
from ..services import engine_sound as es

router = APIRouter(prefix="/me")
MAX_BYTES = 3_000_000      # 40 s de WAV 16 bits mono à 16 kHz = 1,3 Mo ; marge pour 44,1 kHz
MAX_TAKES = 5


def _car(db: Session, user: User, vehicle_id: int) -> UserVehicle:
    v = db.get(UserVehicle, vehicle_id)
    if not v or v.user_id != user.id:
        raise HTTPException(404, "Voiture inconnue")
    return v


def _state(state: str) -> str:
    if state not in es.STATES:
        raise HTTPException(422, "État du moteur inconnu")
    return state


async def _features(file: UploadFile) -> dict:
    data = await file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "Enregistrement trop long : 40 secondes au plus")
    try:
        return es.features(data)
    except es.SoundError as e:
        raise HTTPException(422, str(e)) from None


def _profile(db: Session, car: UserVehicle, state: str) -> VehicleSoundProfile | None:
    return db.scalar(select(VehicleSoundProfile).where(VehicleSoundProfile.user_vehicle_id == car.id,
                                                       VehicleSoundProfile.state == state))


def _status(db: Session, car: UserVehicle) -> dict:
    out = {}
    for st in es.STATES:
        p = _profile(db, car, st)
        checks = db.scalars(select(VehicleSoundCheck).where(VehicleSoundCheck.user_vehicle_id == car.id,
                                                            VehicleSoundCheck.state == st)
                            .order_by(VehicleSoundCheck.created_at.desc(), VehicleSoundCheck.id.desc()).limit(5)).all()
        out[st] = {"takes": len(p.takes) if p else 0, "ready": bool(p and p.profile), "max_takes": MAX_TAKES,
                   "updated_at": p.updated_at.isoformat() if p else None,
                   "checks": [{"id": c.id, "score": c.score, "verdict": c.verdict, "details": c.details,
                               "created_at": c.created_at.isoformat()} for c in checks]}
    return {"vehicle_id": car.id, "states": out}


@router.get("/vehicles/{vehicle_id}/sound")
def sound_status(vehicle_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return _status(db, _car(db, user, vehicle_id))


@router.post("/vehicles/{vehicle_id}/sound/reference", status_code=201)
async def sound_reference(vehicle_id: int, state: str = Query(...), file: UploadFile = File(...),
                          user: User = Depends(current_user), db: Session = Depends(get_db)):
    car, st = _car(db, user, vehicle_id), _state(state)
    feat = await _features(file)
    p = _profile(db, car, st)
    if p is None:
        p = VehicleSoundProfile(user_vehicle_id=car.id, state=st, takes=[])
        db.add(p)
    if len(p.takes or []) >= MAX_TAKES:
        raise HTTPException(409, "Empreinte complète : recommencez-la pour en enregistrer une nouvelle")
    p.takes = [*(p.takes or []), feat]          # nouvelle liste : SQLAlchemy voit le changement du JSON
    p.profile = es.build_profile(p.takes) if len(p.takes) >= 2 else None
    p.updated_at = utcnow()
    db.commit()
    return _status(db, car)


@router.delete("/vehicles/{vehicle_id}/sound/reference", status_code=204)
def sound_reference_reset(vehicle_id: int, state: str = Query(...), user: User = Depends(current_user),
                          db: Session = Depends(get_db)):
    car, st = _car(db, user, vehicle_id), _state(state)
    p = _profile(db, car, st)
    if p:
        db.delete(p)
        db.commit()


@router.post("/vehicles/{vehicle_id}/sound/check", status_code=201)
async def sound_check(vehicle_id: int, state: str = Query(...), file: UploadFile = File(...),
                      user: User = Depends(current_user), db: Session = Depends(get_db)):
    car, st = _car(db, user, vehicle_id), _state(state)
    p = _profile(db, car, st)
    if not p or not p.profile:
        raise HTTPException(409, "Enregistrez d'abord votre moteur quand il va bien (2 prises au moins)")
    feat = await _features(file)
    res = es.compare(p.profile, feat)
    c = VehicleSoundCheck(user_vehicle_id=car.id, state=st, score=res["score"], verdict=res["verdict"], details=res)
    db.add(c)
    db.commit()
    return {**res, "id": c.id, "state": st}
