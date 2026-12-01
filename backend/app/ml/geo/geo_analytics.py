"""Geographic aggregation of complaint statistics + data-driven risk classes (pandas only).

Repeat flags come from the existing recurrence logic (no duplicated complaint-processing rules)."""
import numpy as np
import pandas as pd

from app.ml.recurrence.repeat_detector import repeat_flags
from app.utils.geo_utils import slug, state_slug

LEVELS = ("state", "district", "ward")
LEVEL_COLS = {"state": ("state_id", "state"), "district": ("district_id", "district"), "ward": ("ward_id", "ward")}
PARENT_COL = {"district": "state_id", "ward": "district_id"}
MIN_COMPLAINTS = 5          # below this an area is "Insufficient data" (avoids misleading colours)
ABSOLUTE_FLOOR = 0.25       # areas below this repeat rate are never coloured High/Critical
FALLBACK_BREAKS = [0.25, 0.5, 0.75]
CLASSES = ["Low", "Moderate", "High", "Critical"]


def level_of(area_id: str) -> str:
    n = len(area_id.split("__"))
    if n not in (1, 2, 3):
        raise ValueError("malformed area id")
    return LEVELS[n - 1]


def add_area_ids(d: pd.DataFrame) -> pd.DataFrame:
    d = d.copy()
    d["state_id"] = d["state"].map(lambda s: state_slug(s) or "unspecified")
    d["district_id"] = d["state_id"] + "__" + d["district"].map(lambda s: slug(s) or "unspecified")
    d["ward_id"] = d["district_id"] + "__" + d["ward"].map(lambda s: slug(s) or "unspecified")
    return d


def with_repeat_flags(d: pd.DataFrame) -> pd.DataFrame:
    """is_repeat per complaint, computed within (state, district, ward, category) groups."""
    d = d.copy()
    if d.empty:
        d["is_repeat"] = pd.Series(dtype=bool)
        return d
    flags = pd.concat([repeat_flags(g) for _, g in d.groupby(["state", "district", "ward", "category"])])
    d["is_repeat"] = flags.reindex(d.index).fillna(False).astype(bool)
    return d


def aggregate(d: pd.DataFrame, level: str, parent_id: str | None = None) -> list[dict]:
    id_col, name_col = LEVEL_COLS[level]
    if parent_id and level in PARENT_COL:
        d = d[d[PARENT_COL[level]] == parent_id]
    rows = []
    for aid, g in d.groupby(id_col):
        total = len(g)
        rep = g[g["is_repeat"]]
        days = (g["resolution_date"] - g["complaint_date"]).dt.days.dropna()
        rows.append({
            "area_id": aid, "name": g[name_col].mode().iloc[0] or "Unspecified", "level": level,
            "total": total, "repeat": int(len(rep)), "repeat_rate": round(len(rep) / total, 4),
            "resolved": int((g["status"] == "Resolved").sum()), "open": int((g["status"] == "Open").sum()),
            "reopened": int((g["status"] == "Reopened").sum()),
            "top_category": g["category"].mode().iloc[0],
            "top_recurring_issue": rep["category"].mode().iloc[0] if len(rep) else None,
            "avg_resolution_days": round(float(days.mean()), 1) if len(days) else None,
        })
    return rows


def classify(rows: list[dict]) -> tuple[list[dict], dict]:
    """Assign Low/Moderate/High/Critical from the distribution of repeat rates actually calculated
    (quartiles of the areas shown). Falls back to fixed breaks when there is too little spread."""
    eligible = [r["repeat_rate"] for r in rows if r["total"] >= MIN_COMPLAINTS]
    if len(set(eligible)) >= 4:
        breaks = [float(x) for x in np.quantile(eligible, [0.25, 0.5, 0.75])]
        method = "quartiles of the repeat rates of the areas currently shown"
    else:
        breaks, method = FALLBACK_BREAKS, "fixed fallback breaks (too few areas to compute quartiles)"
    for r in rows:
        if r["total"] < MIN_COMPLAINTS:
            r["risk_class"] = "Insufficient data"
            continue
        idx = sum(r["repeat_rate"] > b for b in breaks)
        if r["repeat_rate"] < ABSOLUTE_FLOOR:
            idx = min(idx, 1)
        r["risk_class"] = CLASSES[idx]
    fmt = lambda x: f"{x * 100:.0f}%"
    legend = {"method": method, "min_complaints": MIN_COMPLAINTS, "absolute_floor": ABSOLUTE_FLOOR,
              "breaks": [round(b, 4) for b in breaks],
              "classes": [{"class": "Low", "range": f"<= {fmt(breaks[0])}"},
                          {"class": "Moderate", "range": f"{fmt(breaks[0])} - {fmt(breaks[1])}"},
                          {"class": "High", "range": f"{fmt(breaks[1])} - {fmt(breaks[2])}"},
                          {"class": "Critical", "range": f"> {fmt(breaks[2])}"},
                          {"class": "Insufficient data", "range": f"< {MIN_COMPLAINTS} complaints"}]}
    return rows, legend
