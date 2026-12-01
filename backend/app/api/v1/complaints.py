from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.firebase_auth import require_admin_user, require_current_user
from app.models import DemoSubmission
from app.schemas.complaint import CategoryCorrection, ComplaintCreate, SimilarQuery
from app.services import complaint_service as svc

router = APIRouter(prefix="/complaints", tags=["complaints"])


@router.get("")
def list_complaints(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), search: str | None = None,
                    department: str | None = None, district: str | None = None, category: str | None = None,
                    status: str | None = Query(None, pattern="^(Open|Resolved|Reopened)$"),
                    date_from: date | None = None, date_to: date | None = None, db: Session = Depends(get_db)):
    return svc.list_complaints(db, page, page_size, search, department, district, category, status, date_from, date_to)


@router.post("", status_code=201)
def create_complaint(body: ComplaintCreate, current_user: dict = Depends(require_current_user),
                     db: Session = Depends(get_db)):
    return svc.create_demo_submission(db, current_user["uid"], body.model_dump())


@router.post("/similar")
def similar(body: SimilarQuery, db: Session = Depends(get_db)):
    return svc.similar_to_text(db, body.text, body.k, body.threshold)


@router.get("/{ref_id}/status")
def track_status(ref_id: str, current_user: dict = Depends(require_current_user), db: Session = Depends(get_db)):
    submission = db.scalar(select(DemoSubmission).where(DemoSubmission.tracking_id == ref_id))
    if submission:
        if submission.owner_uid != current_user["uid"]:
            raise HTTPException(404, "Complaint not found")
        return {
            "tracking_id": submission.tracking_id,
            "status": submission.status,
            "submitted_on": submission.complaint_date.isoformat(),
            "state": submission.state,
            "district": submission.district,
            "area": submission.area,
            "category": submission.category,
            "resolution_date": submission.resolution_date.isoformat() if submission.resolution_date else None,
            "resolution_action": submission.resolution_action or None,
        }
    out = svc.track_status(db, ref_id)
    if not out:
        raise HTTPException(404, "Complaint not found")
    return out


@router.get("/{ref_id}")
def detail(ref_id: str, db: Session = Depends(get_db)):
    out = svc.get_detail(db, ref_id)
    if not out:
        raise HTTPException(404, "Complaint not found")
    return out


@router.patch("/{ref_id}/category")
def correct(ref_id: str, body: CategoryCorrection, _admin: dict = Depends(require_admin_user),
            db: Session = Depends(get_db)):
    out = svc.correct_category(db, ref_id, body.category)
    if not out:
        raise HTTPException(404, "Complaint not found")
    return out
