import pandas as pd

from app.ml.recurrence.impact_analyzer import PENDING, impact


def _d(dates):
    d = pd.DataFrame({"complaint_date": pd.to_datetime(dates), "status": "Open", "reopen_count": 0,
                      "resolution_date": pd.NaT, "resolution_action": ""})
    return d


def test_30_and_60_day_comparison():
    action = pd.Timestamp("2026-06-01")
    before = [action - pd.Timedelta(days=i) for i in range(1, 21)]      # 20 complaints in prior 30d
    after = [action + pd.Timedelta(days=i * 3) for i in range(0, 5)]    # 5 in next 30d
    res = impact(_d(before + after), action, action + pd.Timedelta(days=70))
    w30 = res["windows"]["30"]
    assert w30["before_count"] == 20 and w30["after_count"] == 5
    assert w30["estimated_recurrence_change_pct"] == -75.0
    assert res["windows"]["60"]["status"] == "ready"
    assert "causation" in res["caveat"]


def test_pending_when_not_enough_follow_up():
    action = pd.Timestamp("2026-06-01")
    res = impact(_d([action - pd.Timedelta(days=3)]), action, action + pd.Timedelta(days=10))
    assert res["windows"]["30"]["status"] == "pending" and res["windows"]["30"]["message"] == PENDING
    assert res["overall"] == PENDING


def test_60_day_pending_while_30_ready():
    action = pd.Timestamp("2026-06-01")
    res = impact(_d([action - pd.Timedelta(days=3)]), action, action + pd.Timedelta(days=45))
    assert res["windows"]["30"]["status"] == "ready" and res["windows"]["60"]["status"] == "pending"
