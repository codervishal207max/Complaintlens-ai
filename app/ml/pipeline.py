"""End-to-end deterministic analytics pipeline: clusters -> metrics -> quality -> evidence -> hypothesis -> actions."""
import numpy as np
import pandas as pd

from app.ml.clustering.complaint_clusterer import find_clusters
from app.ml.recommendations.action_generator import recommend
from app.ml.recurrence.repeat_detector import group_metrics
from app.ml.recurrence.resolution_analyzer import resolution_quality
from app.ml.root_cause.evidence_extractor import build_evidence
from app.ml.root_cause.root_cause_engine import generate_hypothesis

LABELS = {"water_supply": "Water supply", "streetlight": "Streetlight", "road_damage": "Road damage",
          "garbage_collection": "Garbage collection", "drainage": "Drainage", "electricity": "Electricity",
          "document_delay": "Document delay"}
REQUIRED = ["id", "description", "category", "department", "district", "ward", "language", "complaint_date",
            "status", "resolution_date", "resolution_action", "reopen_count"]


def prepare_frame(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy().reset_index(drop=True)
    d["complaint_date"] = pd.to_datetime(d["complaint_date"])
    d["resolution_date"] = pd.to_datetime(d["resolution_date"], errors="coerce")
    d["reopen_count"] = pd.to_numeric(d["reopen_count"], errors="coerce").fillna(0).astype(int)
    d["resolution_action"] = d["resolution_action"].fillna("")
    if "state" not in d.columns:
        d["state"] = ""
    d["state"] = d["state"].fillna("").astype(str)
    return d


def run_analysis(df: pd.DataFrame, X: np.ndarray, min_cluster_size: int = 5, eps: float = 0.7) -> list[dict]:
    d = prepare_frame(df)
    if d.empty:
        return []
    as_of = d["complaint_date"].max()
    district_cat_totals = d.groupby(["state", "district", "category"]).size().to_dict()
    results = []
    for c in find_clusters(d, X, min_cluster_size, eps):
        g = d.loc[c["positions"]]
        m = group_metrics(g, as_of)
        q = resolution_quality(g, m, as_of)
        geo = round(len(g) / district_cat_totals[(c["state"], c["district"], c["category"])], 4)
        ev = build_evidence(g, m, q, geo)
        title = f"{LABELS.get(c['category'], c['category'])} complaints - {c['ward']}, {c['district']}"
        hyp = generate_hypothesis(c["category"], len(g), ev, q)
        rec = recommend(c["category"], hyp, q, len(g), title)
        results.append({"cluster_id": c["cluster_id"], "title": title, "category": c["category"],
                        "department": g["department"].mode().iloc[0], "state": c["state"], "district": c["district"], "ward": c["ward"],
                        "complaint_ids": g["id"].tolist(), "metrics": m, "quality": q, "evidence": ev,
                        "hypothesis": hyp, "recommendation": rec})
    results.sort(key=lambda r: (-r["quality"]["score"], -r["metrics"]["total"]))
    return results
