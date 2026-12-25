"""Deuxième avis d'un mécanicien (05/12/2026) : le client le demande depuis son diagnostic, les mécaniciens de sa
wilaya répondent. Règles dans `services/second_opinion.py`."""
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import SecondOpinion, User
from ..security import current_user, feedback_limiter
from ..services import push
from ..services import second_opinion as so
from .mechanic import verified_mechanic
from .public import _own_session

router = APIRouter()


def _clean(v: str | None) -> str | None:
    return " ".join(v.split()) or None if v else None


class OpinionIn(BaseModel):
    question: str | None = Field(None, max_length=300)

    @field_validator("question")
    @classmethod
    def _q(cls, v):
        return _clean(v)


class AnswerIn(BaseModel):
    verdict: str = Field(pattern="^(confirm|other|unsure)$")
    fault: str | None = Field(None, max_length=80)
    category_id: int | None = None
    note: str | None = Field(None, max_length=500)

    @field_validator("note")
    @classmethod
    def _n(cls, v):
        return _clean(v)


@router.post("/diagnosis/{session_id}/second-opinion", status_code=201, dependencies=[Depends(feedback_limiter)])
def opinion_ask(session_id: int, body: OpinionIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    """Le client envoie son diagnostic aux mécaniciens de sa wilaya (un seul avis par diagnostic)."""
    sess = _own_session(db, session_id, None, user)
    op = so.request(db, sess, user, body.question)
    db.commit()
    push.notify(db, so.mechanics_to_notify(db, op), "opinion.new", "/mecanicien?avis=1",
                vehicle=so.mechanic_out(db, op)["vehicle"] or "")
    return so.client_out(db, op)


@router.get("/diagnosis/{session_id}/second-opinion")
def opinion_get(session_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    """Avis demandé pour ce diagnostic (ou rien) ; une réponse lue est notée comme vue."""
    sess = _own_session(db, session_id, None, user)
    op = db.scalar(select(SecondOpinion).where(SecondOpinion.session_id == sess.id))
    if op is None or op.status == "cancelled":
        return {"opinion": None}
    if op.status == "answered" and op.seen_at is None:
        op.seen_at = datetime.now(timezone.utc)
        db.commit()
    return {"opinion": so.client_out(db, op)}


@router.delete("/diagnosis/{session_id}/second-opinion", status_code=204)
def opinion_cancel(session_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    sess = _own_session(db, session_id, None, user)
    op = db.scalar(select(SecondOpinion).where(SecondOpinion.session_id == sess.id))
    if op is None or op.status != "open":
        raise HTTPException(409, "Cette demande d'avis n'est plus en attente")
    op.status = "cancelled"
    db.commit()


@router.get("/mechanic/opinions")
def opinions_list(status: str = Query("open", pattern="^(open|answered)$"), db: Session = Depends(get_db),
                  user: User = Depends(verified_mechanic)):
    """Mécanicien : demandes d'avis à prendre (sa wilaya d'abord) ou celles auxquelles il a répondu."""
    if status == "open":
        rows = db.scalars(so.visible_query(db, user).limit(100))
    else:
        rows = db.scalars(select(SecondOpinion).where(SecondOpinion.mechanic_user_id == user.id)
                          .order_by(SecondOpinion.answered_at.desc()).limit(100))
    return [so.mechanic_out(db, op) for op in rows]


@router.post("/mechanic/opinions/{opinion_id}/answer")
def opinion_answer(opinion_id: int, body: AnswerIn, db: Session = Depends(get_db), user: User = Depends(verified_mechanic)):
    op = db.get(SecondOpinion, opinion_id)
    visible = op is not None and op.status == "open" and op.id in set(db.scalars(
        so.visible_query(db, user).with_only_columns(SecondOpinion.id)))
    if op is not None and op.status == "answered":
        raise HTTPException(409, "Un autre mécanicien a déjà répondu à cette demande")
    if not visible:
        raise HTTPException(404, "Demande d'avis inconnue")
    op = so.answer(db, op, user, body.verdict, body.fault, body.category_id, body.note)
    push.notify(db, [op.user_id], "opinion.answered", f"/diagnostic/{op.session_id}")
    return so.mechanic_out(db, op)
