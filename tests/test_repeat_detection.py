import pandas as pd

from app.ml.recurrence.repeat_detector import group_metrics, repeat_flags
from app.ml.recurrence.resolution_analyzer import resolution_quality


def _frame(rows):
    d = pd.DataFrame(rows, columns=["complaint_date", "status", "resolution_date", "reopen_count", "resolution_action"])
    for c in ("complaint_date", "resolution_date"):
        d[c] = pd.to_datetime(d[c])
    return d


def test_repeat_after_resolution_within_window():
    d = _frame([("2026-01-01", "Resolved", "2026-01-05", 0, "Pothole patched"),
                ("2026-01-20", "Open", None, 0, ""),      # within 30d of resolution -> repeat
                ("2026-06-01", "Open", None, 0, "")])     # far later -> not a repeat
    f = repeat_flags(d)
    assert list(f.values) == [False, True, False]


def test_reopened_counts_as_repeat():
    d = _frame([("2026-01-01", "Reopened", "2026-01-03", 2, "Bulb replaced")])
    assert bool(repeat_flags(d).iloc[0]) is True


def test_group_metrics_and_trend():
    rows = [("2026-03-01", "Resolved", "2026-03-04", 0, "Tanker supplied temporarily")]
    rows += [(f"2026-05-{day:02d}", "Open", None, 0, "") for day in range(1, 11)]
    d = _frame(rows)
    m = group_metrics(d, pd.Timestamp("2026-05-10"))
    assert m["total"] == 11 and m["open"] == 10 and m["resolved"] == 1
    assert m["avg_resolution_days"] == 3.0
    assert m["trend"] == "Increasing" and 0 <= m["repeat_rate"] <= 1


def test_quality_rules_are_transparent_and_non_personal():
    rows = [(f"2026-04-{i:02d}", "Reopened", f"2026-04-{i + 1:02d}", 1, "Tanker supplied temporarily") for i in range(1, 9)]
    d = _frame(rows)
    as_of = pd.Timestamp("2026-06-30")
    q = resolution_quality(d, group_metrics(d, as_of), as_of)
    assert q["level"] == "High risk" and q["score"] == sum(s["points"] for s in q["signals"])
    assert all("rule" in s for s in q["signals"])
    assert "officer" in q["note"] and "not" in q["note"]
