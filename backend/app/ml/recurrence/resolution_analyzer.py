"""Transparent, rule-based resolution-quality indicator.

Focuses on service-delivery patterns for a location+service. It never scores or ranks
individual officers.
"""
import re

import pandas as pd

TEMPORARY_RX = re.compile(r"temporar|tanker|patch|bulb replaced|fuse replaced|manually|special pickup|forwarded", re.I)

RULES = [  # (key, description, points)
    ("reopen_rate", "Share of complaints reopened >= 15%", 25),
    ("repeat_after_resolution", "Share of complaints recurring within 30 days of a resolution (or reopened) >= 50%", 25),
    ("temporary_fix_share", "Temporary-type resolutions >= 50% of recorded actions", 20),
    ("increasing_trend", "Last-30-day volume > 1.25x prior 30 days", 15),
    ("long_running_unresolved", ">= 3 complaints open/reopened for more than 30 days", 15),
]


def temporary_share(d: pd.DataFrame) -> tuple[float, int]:
    acts = d["resolution_action"].fillna("").astype(str)
    acts = acts[acts.str.strip() != ""]
    if acts.empty:
        return 0.0, 0
    return float(acts.map(lambda a: bool(TEMPORARY_RX.search(a))).mean()), len(acts)


def resolution_quality(d: pd.DataFrame, m: dict, as_of: pd.Timestamp) -> dict:
    tshare, n_actions = temporary_share(d)
    unresolved_old = int(((d["status"].isin(["Open", "Reopened"])) &
                          (d["complaint_date"] < as_of - pd.Timedelta(days=30))).sum())
    sig = {
        "reopen_rate": (m["reopen_rate"], m["reopen_rate"] >= 0.15),
        "repeat_after_resolution": (m["repeat_rate"], m["repeat_rate"] >= 0.5),
        "temporary_fix_share": (round(tshare, 4), n_actions >= 3 and tshare >= 0.5),
        "increasing_trend": (m["trend"], m["trend"] == "Increasing"),
        "long_running_unresolved": (unresolved_old, unresolved_old >= 3),
    }
    signals, score = [], 0
    for key, desc, pts in RULES:
        val, hit = sig[key]
        score += pts if hit else 0
        signals.append({"signal": key, "rule": desc, "value": val, "triggered": hit, "points": pts if hit else 0})
    level = "High risk" if score >= 60 else "Moderate risk" if score >= 30 else "Low risk"
    return {"score": score, "level": level, "signals": signals,
            "note": "Indicator describes service-delivery patterns for this location and service; "
                    "it is not an assessment of any individual officer."}
