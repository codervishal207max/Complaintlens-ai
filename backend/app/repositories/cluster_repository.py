from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from app.models import (AnalysisLog, Cluster, ClusterEvidence, Complaint, Intervention, Recommendation,
                        RootCauseReport, RootCauseReview)


def _chunks(seq, n=500):
    for i in range(0, len(seq), n):
        yield seq[i:i + n]


def replace_clusters(db: Session, results: list[dict], narrative_fn) -> None:
    """Rewrite derived tables. Interventions are kept (cluster ids are stable hashes)."""
    db.execute(update(Complaint).values(cluster_id=None))
    db.execute(delete(ClusterEvidence))
    db.execute(delete(RootCauseReport))
    db.execute(delete(Recommendation))
    keep_ids = {r["cluster_id"] for r in results}
    protected = set(db.scalars(select(Intervention.cluster_id)).all())
    for c in db.scalars(select(Cluster)).all():
        if c.id not in keep_ids and c.id not in protected:
            db.execute(delete(RootCauseReview).where(RootCauseReview.cluster_id == c.id))
            db.delete(c)
    db.flush()
    for r in results:
        c = db.get(Cluster, r["cluster_id"]) or Cluster(id=r["cluster_id"])
        c.title, c.category_code, c.department = r["title"], r["category"], r["department"]
        c.state, c.district, c.ward, c.size = r.get("state", ""), r["district"], r["ward"], r["metrics"]["total"]
        c.risk_score, c.risk_level, c.metrics, c.quality = r["quality"]["score"], r["quality"]["level"], r["metrics"], r["quality"]
        db.add(c)
        db.flush()
        db.add(ClusterEvidence(cluster_id=c.id, evidence=r["evidence"]))
        db.add(RootCauseReport(cluster_id=c.id, hypothesis=r["hypothesis"], confidence=r["hypothesis"]["confidence"],
                               narrative=narrative_fn(r), source="rules"))
        rec = r["recommendation"]
        db.add(Recommendation(cluster_id=c.id, issue=rec["issue"], evidence=rec["evidence"],
                              probable_cause=rec["probable_cause"], recommended_action=rec["recommended_action"],
                              priority=rec["priority"], expected_outcome=rec["expected_outcome"],
                              monitoring_period_days=rec["monitoring_period_days"],
                              verification_requirements=rec["verification_requirements"]))
        for part in _chunks(r["complaint_ids"]):
            db.execute(update(Complaint).where(Complaint.ref_id.in_(part)).values(cluster_id=c.id))
    db.add(AnalysisLog(event="clustering_run", detail={"clusters": len(results)}))
    db.commit()
