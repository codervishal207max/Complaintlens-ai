from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.firebase_auth import require_admin_user
from app.ml.recommendations.action_generator import recommend
from app.models import Cluster, Recommendation, RootCauseReport
from app.services import recommendation_service

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.get("")
def list_recs(priority: str | None = Query(None, pattern="^(High|Medium|Low)$"), db: Session = Depends(get_db)):
    return recommendation_service.list_recommendations(db, priority)


@router.post("/generate/{cluster_id}")
def regenerate(cluster_id: str, _admin: dict = Depends(require_admin_user), db: Session = Depends(get_db)):
    c = db.get(Cluster, cluster_id)
    rc = db.scalar(select(RootCauseReport).where(RootCauseReport.cluster_id == cluster_id))
    if not c or not rc:
        raise HTTPException(404, "Cluster not found")
    rec = recommend(c.category_code, rc.hypothesis, c.quality, c.size, c.title)
    row = db.scalar(select(Recommendation).where(Recommendation.cluster_id == cluster_id)) or Recommendation(cluster_id=cluster_id)
    row.issue, row.evidence, row.probable_cause = rec["issue"], rec["evidence"], rec["probable_cause"]
    row.recommended_action, row.priority, row.expected_outcome = rec["recommended_action"], rec["priority"], rec["expected_outcome"]
    row.monitoring_period_days, row.verification_requirements = rec["monitoring_period_days"], rec["verification_requirements"]
    db.add(row)
    db.commit()
    return rec
