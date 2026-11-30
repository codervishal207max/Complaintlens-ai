"""Before/after recurrence analysis for an intervention. Observational only: correlation, not causation."""
import pandas as pd

from app.ml.recurrence.repeat_detector import repeat_flags

PENDING = "Impact assessment pending sufficient observation data."
CAVEAT = ("This compares complaint counts before and after the action date. Other factors (season, "
          "reporting behaviour, parallel works) may also explain changes, so the result shows correlation, "
          "not proven causation.")


def _window(d, flags, start, end):
    m = (d["complaint_date"] >= start) & (d["complaint_date"] < end)
    sub = d[m]
    rep = float(flags.reindex(sub.index).fillna(False).mean()) if len(sub) else 0.0
    return len(sub), round(rep, 4)


def impact(d: pd.DataFrame, action_date: pd.Timestamp, as_of: pd.Timestamp) -> dict:
    """d: complaints of the cluster (complaint_date datetime, status, resolution_date, reopen_count)."""
    flags = repeat_flags(d)
    observed = max((as_of - action_date).days, 0)
    out = {"action_date": action_date.date().isoformat(), "observed_days_after": observed, "windows": {}, "caveat": CAVEAT}
    for days in (30, 60):
        b_n, b_r = _window(d, flags, action_date - pd.Timedelta(days=days), action_date)
        if observed < days:
            out["windows"][str(days)] = {"status": "pending", "message": PENDING, "before_count": b_n}
            continue
        a_n, a_r = _window(d, flags, action_date, action_date + pd.Timedelta(days=days))
        change = round((a_n - b_n) / b_n * 100, 1) if b_n else None
        out["windows"][str(days)] = {"status": "ready", "before_count": b_n, "after_count": a_n,
                                     "before_repeat_rate": b_r, "after_repeat_rate": a_r,
                                     "estimated_recurrence_change_pct": change}
    # weekly trend 8 weeks around action for charting
    trend = []
    for w in range(-8, 9):
        s = action_date + pd.Timedelta(weeks=w)
        if s > as_of:
            break
        n, _ = _window(d, flags, s, s + pd.Timedelta(weeks=1))
        trend.append({"week_offset": w, "complaints": n})
    out["trend"] = trend
    ready = [v for v in out["windows"].values() if v["status"] == "ready"]
    out["overall"] = PENDING if not ready else "Assessment available (see windows)."
    return out
