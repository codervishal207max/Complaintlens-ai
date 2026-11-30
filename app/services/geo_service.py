"""Geographic analytics. Boundaries are read from public GeoJSON files (dataset/geo/); statistics are always
calculated from the complaint database via the existing frame/recurrence logic - nothing is hardcoded."""
import functools
import json
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import pandas as pd
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.ml.geo.geo_analytics import LEVEL_COLS, add_area_ids, aggregate, classify, level_of, with_repeat_flags
from app.ml.pipeline import LABELS, prepare_frame
from app.models import Cluster, ClusterEvidence, Complaint, Recommendation, RootCauseReport
from app.repositories.complaint_repository import complaints_frame
from app.utils.geo_utils import normalize_collection, slug, state_slug

ID_RX = re.compile(r"^[a-z0-9-]+(__[a-z0-9-]+){0,2}$")
DISCLAIMER = ("Aggregated complaint data only. Root causes are evidence-based hypotheses unless verified against "
              "operational records; this view supports, and does not replace, human decision-making.")


@dataclass
class GeoFilters:
    department: str | None = None
    category: str | None = None
    status: str | None = None
    date_from: date | None = None
    date_to: date | None = None
    min_repeat_rate: float | None = None


# ---------------------------------------------------------------- boundaries
def _gpath(*parts: str) -> Path:
    return Path(get_settings().geo_dir).joinpath(*parts)


@functools.lru_cache(maxsize=8)
def _read_json(path: str, mtime: float) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


@functools.lru_cache(maxsize=64)
def _normalized(path: str, mtime: float, level: str, parent: str | None) -> dict:
    return normalize_collection(_read_json(path, mtime), level, parent)


def _collection(filename: tuple[str, ...], level: str, parent: str | None):
    p = _gpath(*filename)
    if not p.exists():
        return None
    return _normalized(str(p), p.stat().st_mtime, level, parent)


def states_geojson():
    return _collection(("india_states.geojson",), "state", None)


def districts_geojson(state_id: str):
    fc = _collection(("india_districts.geojson",), "district", state_id)
    return fc


def wards_geojson(district_id: str):
    if not ID_RX.match(district_id) or district_id.count("__") != 1:
        return None
    return _collection(("wards", f"{district_id}.geojson"), "ward", district_id)


def availability() -> dict:
    wd = _gpath("wards")
    wards = sorted(p.stem for p in wd.glob("*.geojson")) if wd.exists() else []
    src = None
    sp = _gpath("SOURCES.json")
    if sp.exists():
        try:
            src = json.loads(sp.read_text(encoding="utf-8"))
        except ValueError:
            src = None
    return {"states": _gpath("india_states.geojson").exists(), "districts": _gpath("india_districts.geojson").exists(),
            "ward_districts": wards, "sources": src}


def _ids(fc: dict | None) -> set[str] | None:
    return None if fc is None else {f["properties"]["area_id"] for f in fc["features"]}


def _boundary_name(area_id: str, level: str) -> str | None:
    parts = area_id.split("__")
    fc = (states_geojson() if level == "state" else
          districts_geojson(parts[0]) if level == "district" else wards_geojson("__".join(parts[:2])))
    for f in (fc or {}).get("features", []):
        if f["properties"]["area_id"] == area_id:
            return f["properties"]["name"]
    return None


# ---------------------------------------------------------------- data
def build_frame(db: Session, f: GeoFilters) -> pd.DataFrame:
    df = complaints_frame(db, f.date_from, f.date_to, f.department, None, f.category)
    if df.empty:
        return df
    d = with_repeat_flags(add_area_ids(prepare_frame(df)))
    # Repeat flags use full filtered history; the status filter is applied afterwards on purpose.
    return d[d["status"] == f.status] if f.status else d


def _cluster_ids(c: Cluster) -> tuple[str, str, str]:
    s = state_slug(c.state) or "unspecified"
    dist = f"{s}__{slug(c.district) or 'unspecified'}"
    return s, dist, f"{dist}__{slug(c.ward) or 'unspecified'}"


def _is_synthetic(db: Session) -> bool:
    return (db.scalar(select(func.count()).select_from(Complaint).where(Complaint.is_synthetic.is_(True))) or 0) > 0


def hotspots(db: Session, f: GeoFilters, level: str = "state", parent: str | None = None, limit: int = 200) -> dict:
    d = build_frame(db, f)
    counts = d[d["cluster_id"].notna()].groupby("cluster_id").size().to_dict() if not d.empty else {}
    rcs = {r.cluster_id: r for r in db.scalars(select(RootCauseReport)).all()}
    out = []
    for c in db.scalars(select(Cluster)).all():
        n = counts.get(c.id, 0)
        if not n:
            continue
        s, dist, w = _cluster_ids(c)
        if (level == "district" and parent and s != parent) or (level == "ward" and parent and dist != parent):
            continue
        m = c.metrics
        if f.min_repeat_rate is not None and m["repeat_rate"] < f.min_repeat_rate:
            continue
        rc = rcs.get(c.id)
        out.append({"cluster_id": c.id, "title": c.title, "category": c.category_code,
                    "category_label": LABELS.get(c.category_code, c.category_code), "department": c.department,
                    "state": c.state, "district": c.district, "ward": c.ward,
                    "state_id": s, "district_id": dist, "ward_id": w,
                    "complaints": int(n), "complaints_total": c.size, "last_30d": m["last_30d"],
                    "repeat_rate": m["repeat_rate"], "trend": m["trend"], "risk_level": c.risk_level,
                    "risk_score": c.risk_score, "confidence": rc.confidence if rc else None,
                    "probable_root_cause": rc.hypothesis["probable_root_cause"] if rc else None})
    out.sort(key=lambda h: (-h["risk_score"], -h["complaints"]))
    return {"level": level, "parent": parent, "total": len(out), "hotspots": out[:limit], "disclaimer": DISCLAIMER}


def _high_risk_by_area(db: Session, f: GeoFilters, level: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for h in hotspots(db, f, limit=10000)["hotspots"]:
        if h["risk_level"] == "High risk":
            counts[h[f"{level}_id"]] = counts.get(h[f"{level}_id"], 0) + 1
    return counts


def india_summary(db: Session, f: GeoFilters) -> dict:
    d = build_frame(db, f)
    av = availability()
    base = {"availability": av, "synthetic_data": _is_synthetic(db), "disclaimer": DISCLAIMER}
    if d.empty:
        return {**base, "totals": None, "states_with_data": 0, "unmapped": [], "missing_location_complaints": 0}
    states = aggregate(d, "state")
    ids = _ids(states_geojson())
    unmapped = [{"area_id": r["area_id"], "name": r["name"], "total": r["total"]} for r in states
                if ids is not None and r["area_id"] not in ids]
    total, rep = len(d), int(d["is_repeat"].sum())
    return {**base, "totals": {"total": total, "repeat": rep, "repeat_rate": round(rep / total, 4),
                               "resolved": int((d["status"] == "Resolved").sum()),
                               "reopened": int((d["status"] == "Reopened").sum())},
            "states_with_data": len(states), "unmapped": unmapped,
            "missing_location_complaints": int(((d["state"] == "") | (d["district"] == "") | (d["ward"] == "")).sum())}


def complaint_stats(db: Session, f: GeoFilters, level: str, parent: str | None) -> dict:
    if level != "state" and not parent:
        raise ValueError("`parent` is required for district and ward levels")
    d = build_frame(db, f)
    rows = aggregate(d, level, parent) if not d.empty else []
    rows, legend = classify(rows)
    hr = _high_risk_by_area(db, f, level)
    for r in rows:
        r["high_risk_clusters"] = hr.get(r["area_id"], 0)
        r["hidden_by_rate_filter"] = bool(f.min_repeat_rate is not None and r["repeat_rate"] < f.min_repeat_rate)
    fc = (states_geojson() if level == "state" else districts_geojson(parent) if level == "district"
          else wards_geojson(parent))
    ids = _ids(fc)
    unmapped = [{"area_id": r["area_id"], "name": r["name"], "total": r["total"]} for r in rows
                if ids is not None and r["area_id"] not in ids]
    return {"level": level, "parent": parent, "areas": rows, "legend": legend, "boundary_available": ids is not None,
            "unmapped": unmapped, "as_of": d["complaint_date"].max().date().isoformat() if not d.empty else None,
            "disclaimer": DISCLAIMER}


def area_analysis(db: Session, f: GeoFilters, area_id: str) -> dict:
    level = level_of(area_id)
    d = build_frame(db, f)
    parent = None if level == "state" else area_id.rsplit("__", 1)[0]
    rows = classify(aggregate(d, level, parent))[0] if not d.empty else []
    stats = next((r for r in rows if r["area_id"] == area_id), None)
    name = (stats or {}).get("name") or _boundary_name(area_id, level) or area_id.split("__")[-1].replace("-", " ").title()
    g = d[d[LEVEL_COLS[level][0]] == area_id] if not d.empty else d
    cats = [{"category": k, "label": LABELS.get(k, k), "count": int(v)} for k, v in g["category"].value_counts().items()] if len(g) else []
    hs = [h for h in hotspots(db, f, limit=10000)["hotspots"] if h[f"{level}_id"] == area_id]
    ids = [h["cluster_id"] for h in hs[:5]]
    evs = {e.cluster_id: e.evidence for e in db.scalars(select(ClusterEvidence).where(ClusterEvidence.cluster_id.in_(ids))).all()} if ids else {}
    recs = {r.cluster_id: r for r in db.scalars(select(Recommendation).where(Recommendation.cluster_id.in_(ids))).all()} if ids else {}
    rcs = {r.cluster_id: r for r in db.scalars(select(RootCauseReport).where(RootCauseReport.cluster_id.in_(ids))).all()} if ids else {}
    detailed = []
    for h in hs[:5]:
        rc, rec, ev = rcs.get(h["cluster_id"]), recs.get(h["cluster_id"]), evs.get(h["cluster_id"])
        detailed.append({**h,
                         "concentration": ev["geographic_concentration"] if ev else None,
                         "evidence_points": rc.hypothesis["evidence_points"] if rc else [],
                         "root_cause_is_hypothesis": True,
                         "recommendation": {"action": rec.recommended_action, "priority": rec.priority,
                                            "expected_outcome": rec.expected_outcome,
                                            "monitoring_period_days": rec.monitoring_period_days,
                                            "verification_requirements": rec.verification_requirements} if rec else None})
    empty_stats = {"total": 0, "repeat": 0, "repeat_rate": 0.0, "resolved": 0, "open": 0, "reopened": 0,
                   "top_category": None, "top_recurring_issue": None, "avg_resolution_days": None,
                   "risk_class": "Insufficient data"}
    s = {**empty_stats, **(stats or {})}
    s["high_risk_clusters"] = sum(1 for h in hs if h["risk_level"] == "High risk")
    return {"area": {"id": area_id, "name": name, "level": level}, "stats": s,
            "category_breakdown": cats, "hotspots": detailed, "hotspot_count": len(hs),
            "synthetic_data": _is_synthetic(db), "disclaimer": DISCLAIMER}
