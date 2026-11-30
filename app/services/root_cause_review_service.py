from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Cluster, RootCauseReport, RootCauseReview


def latest(db: Session, cluster_id: str) -> RootCauseReview | None:
    return db.scalar(
        select(RootCauseReview)
        .where(RootCauseReview.cluster_id == cluster_id)
        .order_by(RootCauseReview.created_at.desc(), RootCauseReview.id.desc())
        .limit(1)
    )


def record(db: Session, cluster_id: str, decision: str, note: str) -> RootCauseReview:
    if not db.get(Cluster, cluster_id):
        raise LookupError("Cluster not found")
    report = db.scalar(select(RootCauseReport).where(RootCauseReport.cluster_id == cluster_id))
    if report is None:
        raise LookupError("Root-cause hypothesis not found")
    from app.ml.preprocessing.text_cleaner import clean_text

    review = RootCauseReview(
        cluster_id=cluster_id,
        decision=decision,
        note=clean_text(note),
        hypothesis_snapshot=report.hypothesis,
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return review


def summary(db: Session) -> dict:
    latest_reviews = (
        select(
            RootCauseReview.cluster_id.label("cluster_id"),
            RootCauseReview.decision.label("decision"),
            RootCauseReview.hypothesis_snapshot.label("reviewed_hypothesis"),
            func.row_number().over(
                partition_by=RootCauseReview.cluster_id,
                order_by=(RootCauseReview.created_at.desc(), RootCauseReview.id.desc()),
            ).label("position"),
        )
        .subquery()
    )
    rows = db.execute(
        select(latest_reviews.c.decision, latest_reviews.c.reviewed_hypothesis, RootCauseReport.hypothesis)
        .join(RootCauseReport, RootCauseReport.cluster_id == latest_reviews.c.cluster_id)
        .where(latest_reviews.c.position == 1)
    ).all()
    decisions = [decision for decision, reviewed, current in rows if reviewed == current]
    reviewed = len(decisions)
    accepted = decisions.count("accepted")
    rejected = decisions.count("rejected")
    needs_revision = decisions.count("needs_revision")
    return {
        "status": "measured" if reviewed else "awaiting_reviews",
        "reviewed": reviewed,
        "accepted": accepted,
        "rejected": rejected,
        "needs_revision": needs_revision,
        "acceptance_rate": round(accepted / reviewed, 4) if reviewed else None,
        "definition": "Accepted latest reviews matching the current hypothesis, divided by reviewed clusters.",
    }
