from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import Cluster, ClusterEvidence, Complaint, Recommendation, RootCauseReport
from app.schemas.cluster import ClusterSummary
from app.services import complaint_service as svc

router = APIRouter(prefix="/clusters", tags=["clusters"])


@router.get("")
def list_clusters(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), department: str | None = None,
                  district: str | None = None, category: str | None = None,
                  risk_level: str | None = Query(None, pattern="^(High|Moderate|Low) risk$"),
                  db: Session = Depends(get_db)):
    q = select(Cluster)
    for col, val in ((Cluster.department, department), (Cluster.district, district),
                     (Cluster.category_code, category), (Cluster.risk_level, risk_level)):
        if val:
            q = q.where(col == val)
    total = db.scalar(select(func.count()).select_from(q.subquery()))
    rows = db.scalars(q.order_by(Cluster.risk_score.desc(), Cluster.size.desc())
                      .offset((page - 1) * page_size).limit(page_size)).all()
    return {"items": [ClusterSummary.model_validate(r).model_dump() for r in rows], "total": total, "page": page,
            "page_size": page_size}


@router.get("/{cluster_id}")
def cluster_detail(cluster_id: str, db: Session = Depends(get_db)):
    c = db.get(Cluster, cluster_id)
    if not c:
        raise HTTPException(404, "Cluster not found")
    ev = db.scalar(select(ClusterEvidence).where(ClusterEvidence.cluster_id == cluster_id))
    rc = db.scalar(select(RootCauseReport).where(RootCauseReport.cluster_id == cluster_id))
    rec = db.scalar(select(Recommendation).where(Recommendation.cluster_id == cluster_id))
    rows = db.execute(svc._base_query().where(Complaint.cluster_id == cluster_id)
                      .order_by(Complaint.complaint_date.desc()).limit(25)).all()
    return {**ClusterSummary.model_validate(c).model_dump(), "quality": c.quality,
            "evidence": ev.evidence if ev else None,
            "root_cause": {"hypothesis": rc.hypothesis, "confidence": rc.confidence, "narrative": rc.narrative,
                           "source": rc.source} if rc else None,
            "recommendation": {"issue": rec.issue, "recommended_action": rec.recommended_action,
                               "priority": rec.priority, "evidence": rec.evidence,
                               "probable_cause": rec.probable_cause, "expected_outcome": rec.expected_outcome,
                               "monitoring_period_days": rec.monitoring_period_days,
                               "verification_requirements": rec.verification_requirements} if rec else None,
            "recent_complaints": [svc.to_dict(x, cat, dep) for x, cat, dep in rows],
            "disclaimer": "Root causes are hypotheses; this system supports human decision-making."}
