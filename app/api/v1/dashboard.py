from datetime import date

import pandas as pd
from fastapi import APIRouter, Depends
from sqlalchemy import distinct, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.ml.embeddings.embedding_service import EmbeddingService
from app.ml.evaluation import evaluate_classifier, evaluate_similarity
from app.models import Complaint, Department, ServiceCategory
from app.repositories.complaint_repository import complaints_frame
from app.services import analytics_service as an
from app.services import dashboard_service, intervention_service
from app.services import root_cause_review_service

router = APIRouter(prefix="/dashboard", tags=["dashboard"])
_eval_cache: dict = {}


@router.get("/stats")
def stats(date_from: date | None = None, date_to: date | None = None, department: str | None = None,
          district: str | None = None, category: str | None = None, db: Session = Depends(get_db)):
    return dashboard_service.stats(db, date_from, date_to, department, district, category)


@router.get("/filters")
def filters(db: Session = Depends(get_db)):
    return {"departments": sorted(db.scalars(select(Department.name)).all()),
            "districts": sorted(db.scalars(select(distinct(Complaint.district))).all()),
            "categories": sorted(db.scalars(select(ServiceCategory.code)).all())}


@router.get("/evaluation")
def evaluation(refresh: bool = False, db: Session = Depends(get_db)):
    """Measured metrics use SYNTHETIC labels; the rest need human review / real deployment data."""
    if refresh or "result" not in _eval_cache:
        s = get_settings()
        measured = {}
        try:
            test = pd.read_csv(s.eval_dataset_path).rename(columns={"complaint_id": "id"})
            train = complaints_frame(db)
            train = train[train["category"] != "unassigned"]
            if len(train) >= 50:
                measured["classification"] = evaluate_classifier(train, test)
                measured["similarity"] = evaluate_similarity(test, EmbeddingService(s.embedding_backend))
            else:
                measured["note"] = "Load the demo dataset first."
        except FileNotFoundError:
            measured["note"] = "Evaluation dataset not found."
        _eval_cache["result"] = measured
    ds = dashboard_service.stats(db)
    return {"measured": _eval_cache["result"],
            "computed_from_data": {"repeat_complaint_rate": ds["totals"]["repeat_rate"],
                                   "intervention_closure": intervention_service.closure_rate(db)},
            "requires_human_review_or_deployment": {
                "root_cause_review_acceptance": root_cause_review_service.summary(db),
                "time_to_identify_recurring_issues": "Needs real-world deployment timing data; not measured here."},
            "disclaimer": "No accuracy figure here should be read as real-world performance."}
