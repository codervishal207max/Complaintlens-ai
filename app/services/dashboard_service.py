"""All dashboard numbers are calculated from the database - nothing is hard-coded."""
import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ml.pipeline import prepare_frame
from app.ml.recurrence.repeat_detector import repeat_flags
from app.models import Cluster
from app.repositories.complaint_repository import complaints_frame


def stats(db: Session, date_from=None, date_to=None, department=None, district=None, category=None) -> dict:
    df = complaints_frame(db, date_from, date_to, department, district, category)
    cq = select(Cluster)
    if department:
        cq = cq.where(Cluster.department == department)
    if district:
        cq = cq.where(Cluster.district == district)
    if category:
        cq = cq.where(Cluster.category_code == category)
    clusters = list(db.scalars(cq).all())
    high = [c for c in clusters if c.risk_level == "High risk"]
    if df.empty:
        return {"totals": {"total": 0, "resolved": 0, "open": 0, "reopened": 0, "repeat_rate": 0,
                           "avg_resolution_days": None, "high_risk_clusters": len(high)},
                "by_department": [], "by_district": [], "by_category": [], "trend": [], "alerts": [],
                "top_clusters": []}
    d = prepare_frame(df)
    as_of = d["complaint_date"].max()
    flags = pd.concat([repeat_flags(g) for _, g in d.groupby(["district", "ward", "category"])])
    res_days = (d["resolution_date"] - d["complaint_date"]).dt.days.dropna()
    vc = lambda col: [{"name": k, "count": int(v)} for k, v in d[col].value_counts().items()]
    weekly = d.set_index("complaint_date").resample("W")["id"].count()
    trend = [{"week": k.date().isoformat(), "complaints": int(v)} for k, v in weekly.items()]
    alerts = []
    for (dist, ward, cat), g in d.groupby(["district", "ward", "category"]):
        recent = int((g["complaint_date"] > as_of - pd.Timedelta(days=30)).sum())
        prior = int(((g["complaint_date"] <= as_of - pd.Timedelta(days=30)) &
                     (g["complaint_date"] > as_of - pd.Timedelta(days=60))).sum())
        if recent >= 4 and recent > prior * 1.5:
            alerts.append({"district": dist, "ward": ward, "category": cat, "last_30d": recent, "prior_30d": prior,
                           "message": f"{recent} complaints in last 30 days vs {prior} in the 30 days before"})
    alerts.sort(key=lambda a: -a["last_30d"])
    top = sorted(clusters, key=lambda c: (-c.risk_score, -c.size))[:5]
    return {"as_of": as_of.date().isoformat(),
            "totals": {"total": len(d), "resolved": int((d["status"] == "Resolved").sum()),
                       "open": int((d["status"] == "Open").sum()), "reopened": int((d["status"] == "Reopened").sum()),
                       "repeat_rate": round(float(flags.mean()), 4),
                       "avg_resolution_days": round(float(res_days.mean()), 1) if len(res_days) else None,
                       "high_risk_clusters": len(high)},
            "by_department": vc("department"), "by_district": vc("district"), "by_category": vc("category"),
            "trend": trend, "alerts": alerts[:8],
            "top_clusters": [{"id": c.id, "title": c.title, "size": c.size, "risk_level": c.risk_level,
                              "risk_score": c.risk_score, "repeat_rate": c.metrics["repeat_rate"]} for c in top]}
