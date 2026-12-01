from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.firebase_auth import require_admin_user
from app.models import RootCauseReport
from app.schemas.root_cause import RootCauseOut, RootCauseReviewCreate, RootCauseReviewOut
from app.services import root_cause_review_service, root_cause_service

router = APIRouter(prefix="/root-cause", tags=["root-cause"])


def _out(r: RootCauseReport) -> dict:
    return RootCauseOut(cluster_id=r.cluster_id, hypothesis=r.hypothesis, confidence=r.confidence,
                        narrative=r.narrative, source=r.source).model_dump()


@router.get("/{cluster_id}")
def get_report(cluster_id: str, db: Session = Depends(get_db)):
    r = db.scalar(select(RootCauseReport).where(RootCauseReport.cluster_id == cluster_id))
    if not r:
        raise HTTPException(404, "No root-cause report for this cluster")
    return _out(r)


@router.post("/{cluster_id}/analyze")
def analyze(cluster_id: str, _admin: dict = Depends(require_admin_user), db: Session = Depends(get_db)):
    """Generate an LLM explanation of the structured evidence (falls back to rule-based text)."""
    try:
        root_cause_service.analyze(db, cluster_id)
    except LookupError:
        raise HTTPException(404, "Cluster not found")
    return _out(db.scalar(select(RootCauseReport).where(RootCauseReport.cluster_id == cluster_id)))


@router.get("/{cluster_id}/review", response_model=RootCauseReviewOut | None)
def get_review(cluster_id: str, db: Session = Depends(get_db)):
    report = db.scalar(select(RootCauseReport).where(RootCauseReport.cluster_id == cluster_id))
    if report is None:
        raise HTTPException(404, "Root-cause hypothesis not found")
    return root_cause_review_service.latest(db, cluster_id)


@router.post("/{cluster_id}/review", response_model=RootCauseReviewOut, status_code=201)
def submit_review(cluster_id: str, body: RootCauseReviewCreate, _admin: dict = Depends(require_admin_user),
                  db: Session = Depends(get_db)):
    try:
        return root_cause_review_service.record(db, cluster_id, body.decision, body.note)
    except LookupError as exc:
        raise HTTPException(404, str(exc)) from exc
