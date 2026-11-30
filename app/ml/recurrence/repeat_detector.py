"""Deterministic repeat-complaint metrics for a set of related complaints."""
import pandas as pd


RECURRENCE_WINDOW_DAYS = 30


def repeat_flags(d: pd.DataFrame) -> pd.Series:
    """A complaint is a 'repeat' if it was reopened, or filed within RECURRENCE_WINDOW_DAYS after an
    earlier complaint in the same group was resolved (the problem came back after resolution)."""
    d = d.sort_values("complaint_date")
    res_dates = []  # resolution dates of earlier complaints
    flags = {}
    window = pd.Timedelta(days=RECURRENCE_WINDOW_DAYS)
    for idx, row in d.iterrows():
        cd = row["complaint_date"]
        after_res = any(r <= cd <= r + window for r in res_dates)
        flags[idx] = bool(after_res or row.get("reopen_count", 0) > 0 or row.get("status") == "Reopened")
        rd = row.get("resolution_date")
        if pd.notna(rd):
            res_dates.append(rd)
    return pd.Series(flags)


def group_metrics(d: pd.DataFrame, as_of: pd.Timestamp) -> dict:
    n = len(d)
    flags = repeat_flags(d)
    reopened = int(((d["reopen_count"] > 0) | (d["status"] == "Reopened")).sum())
    res_days = (d["resolution_date"] - d["complaint_date"]).dt.days.dropna()
    recent = int((d["complaint_date"] > as_of - pd.Timedelta(days=30)).sum())
    prior = int(((d["complaint_date"] <= as_of - pd.Timedelta(days=30)) &
                 (d["complaint_date"] > as_of - pd.Timedelta(days=60))).sum())
    if recent >= 3 and recent > prior * 1.25:
        trend = "Increasing"
    elif prior >= 3 and recent < prior * 0.75:
        trend = "Decreasing"
    else:
        trend = "Stable"
    start, end = d["complaint_date"].min(), d["complaint_date"].max()
    span = max((end - start).days, 1)
    return {
        "total": n,
        "open": int((d["status"] == "Open").sum()),
        "resolved": int((d["status"] == "Resolved").sum()),
        "reopened": reopened,
        "repeat_count": int(flags.sum()),
        "repeat_rate": round(float(flags.mean()), 4) if n else 0.0,
        "reopen_rate": round(reopened / n, 4) if n else 0.0,
        "avg_resolution_days": round(float(res_days.mean()), 1) if len(res_days) else None,
        "first_complaint": start.date().isoformat(), "last_complaint": end.date().isoformat(),
        "span_days": span, "complaints_per_30d": round(n / span * 30, 2),
        "last_30d": recent, "prior_30d": prior, "trend": trend,
    }
