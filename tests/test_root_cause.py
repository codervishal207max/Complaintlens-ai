import pandas as pd

from app.ml.pipeline import REQUIRED, run_analysis
from app.ml.root_cause.root_cause_engine import INSUFFICIENT, generate_hypothesis
from tests.helpers import demo

QUALITY = {"score": 60, "level": "High risk", "signals": [{"signal": "temporary_fix_share", "triggered": True}]}
METRICS = {"repeat_rate": 0.9, "reopen_rate": 0.3, "trend": "Stable"}


def test_pipeline_report_has_all_required_fields():
    df, _, X = demo()
    res = run_analysis(df, X)
    assert res
    r = res[0]
    for key in ("title", "category", "department", "district", "ward", "metrics", "quality", "evidence",
                "hypothesis", "recommendation", "complaint_ids"):
        assert key in r
    for key in ("probable_root_cause", "confidence", "evidence_points"):
        assert key in r["hypothesis"]
    for key in ("recommended_action", "priority", "expected_outcome", "monitoring_period_days",
                "verification_requirements", "evidence", "probable_cause", "issue"):
        assert key in r["recommendation"]


def test_hypotheses_are_labeled_as_hypotheses():
    df, _, X = demo()
    for r in run_analysis(df, X):
        h = r["hypothesis"]
        assert h["key"] == "insufficient" or "HYPOTHESIS" in h["probable_root_cause"]


def test_insufficient_evidence_when_cues_missing():
    ev = {"concept_shares": {"water": 1.0}, "metrics": METRICS}
    h = generate_hypothesis("water_supply", 20, ev, QUALITY)
    assert h["probable_root_cause"] == INSUFFICIENT and h["confidence"] == "Insufficient"


def test_insufficient_evidence_when_too_few_complaints():
    ev = {"concept_shares": {"leak": 1.0}, "metrics": METRICS}
    assert generate_hypothesis("water_supply", 3, ev, QUALITY)["key"] == "insufficient"


def test_supported_hypothesis_uses_only_data_cues():
    ev = {"concept_shares": {"leak": 0.8}, "metrics": METRICS}
    h = generate_hypothesis("water_supply", 40, ev, QUALITY)
    assert h["key"] == "pipeline_leak" and h["confidence"] in ("High", "Medium")
    assert "80%" in h["evidence_points"][0]


def test_recommendations_never_claim_action_done():
    df, _, X = demo()
    for r in run_analysis(df, X):
        text = " ".join(str(v) for v in r["recommendation"].values()).lower()
        assert "has been" not in text and "was performed" not in text


def test_no_officer_names_or_blame_in_output():
    df, _, X = demo()
    blob = str(run_analysis(df, X)).lower()
    assert "officer is" not in blob and "negligen" not in blob
