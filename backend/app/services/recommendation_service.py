from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Cluster, Recommendation


def list_recommendations(db: Session, priority: str | None = None) -> list[dict]:
    q = select(Recommendation, Cluster).join(Cluster, Cluster.id == Recommendation.cluster_id)
    if priority:
        q = q.where(Recommendation.priority == priority)
    rows = db.execute(q).all()
    order = {"High": 0, "Medium": 1, "Low": 2}
    out = [{"id": r.id, "cluster_id": r.cluster_id, "cluster_title": c.title, "department": c.department,
            "issue": r.issue, "evidence": r.evidence, "probable_cause": r.probable_cause,
            "recommended_action": r.recommended_action, "priority": r.priority,
            "expected_outcome": r.expected_outcome, "monitoring_period_days": r.monitoring_period_days,
            "verification_requirements": r.verification_requirements,
            "disclaimer": "Recommended only. Not an indication that any action has been taken."}
           for r, c in rows]
    return sorted(out, key=lambda x: (order.get(x["priority"], 3), x["cluster_title"]))
