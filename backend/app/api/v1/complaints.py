from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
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
def create_complaint(body: ComplaintCreate, db: Session = Depends(get_db)):
    return svc.create(db, body.model_dump())


@router.post("/similar")
def similar(body: SimilarQuery, db: Session = Depends(get_db)):
    return svc.similar_to_text(db, body.text, body.k, body.threshold)


@router.get("/{ref_id}/status")
def track_status(ref_id: str, db: Session = Depends(get_db)):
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
def correct(ref_id: str, body: CategoryCorrection, db: Session = Depends(get_db)):
    out = svc.correct_category(db, ref_id, body.category)
    if not out:
        raise HTTPException(404, "Complaint not found")
    return out
