import pandas as pd
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.ml.pipeline import prepare_frame
from app.ml.recurrence.impact_analyzer import impact
from app.models import Cluster, Complaint, Intervention, InterventionMonitoring
from app.repositories.complaint_repository import complaints_frame


def create(db: Session, data: dict) -> Intervention:
    if not db.get(Cluster, data["cluster_id"]):
        raise LookupError("cluster not found")
    i = Intervention(**data)
    db.add(i)
    db.commit()
    return i


def impact_for(db: Session, iv: Intervention) -> dict:
    df = complaints_frame(db)
    ids = set(db.scalars(select(Complaint.ref_id).where(Complaint.cluster_id == iv.cluster_id)).all())
    d = prepare_frame(df[df["id"].isin(ids)])
    if d.empty:
        return {"overall": "Impact assessment pending sufficient observation data.", "windows": {}, "trend": []}
    as_of = d["complaint_date"].max()
    res = impact(d, pd.Timestamp(iv.action_date), as_of)
    res["intervention_status"] = iv.status
    res["intervention_id"] = iv.id
    for days, w in res["windows"].items():
        if w["status"] == "ready":
            db.add(InterventionMonitoring(intervention_id=iv.id, window_days=int(days), before_count=w["before_count"],
                                          after_count=w["after_count"], change_pct=w["estimated_recurrence_change_pct"],
                                          snapshot=w))
    db.commit()
    return res


def closure_rate(db: Session) -> dict:
    total = db.scalar(select(func.count(Intervention.id))) or 0
    done = db.scalar(select(func.count(Intervention.id)).where(Intervention.status.in_(["Completed", "Verified"]))) or 0
    return {"total": total, "closed": done, "rate": round(done / total, 4) if total else None}
