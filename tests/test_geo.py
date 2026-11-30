import pandas as pd

from app.ml.geo.geo_analytics import add_area_ids, aggregate, classify, level_of, with_repeat_flags
from app.utils.geo_utils import normalize_collection, slug, state_slug
from tests.helpers import demo

# Tiny TEST-ONLY square geometry used to exercise the parser. Never used by the application.
_SQ = {"type": "Polygon", "coordinates": [[[0, 0], [0, 1], [1, 1], [1, 0], [0, 0]]]}


def test_slugs_and_aliases():
    assert slug("Madhya Pradesh") == "madhya-pradesh"
    assert slug("Jammu & Kashmir") == "jammu-and-kashmir"
    assert state_slug("Orissa") == "odisha"
    assert slug(None) == ""


def test_level_inference():
    assert level_of("madhya-pradesh") == "state"
    assert level_of("madhya-pradesh__bhopal") == "district"
    assert level_of("madhya-pradesh__bhopal__ward-3") == "ward"


def test_normalize_state_and_district_collections():
    states = {"features": [{"properties": {"shapeName": "Madhya Pradesh"}, "geometry": _SQ},
                           {"properties": {"shapeName": ""}, "geometry": _SQ},      # unnamed -> skipped
                           {"properties": {"shapeName": "Goa"}, "geometry": None}]}  # no geometry -> skipped
    n = normalize_collection(states, "state")
    assert [f["properties"]["area_id"] for f in n["features"]] == ["madhya-pradesh"]
    districts = {"features": [{"properties": {"name": "Bhopal", "state": "Madhya Pradesh"}, "geometry": _SQ},
                              {"properties": {"name": "Pune", "state": "Maharashtra"}, "geometry": _SQ}]}
    d = normalize_collection(districts, "district", "madhya-pradesh")
    assert [f["properties"]["area_id"] for f in d["features"]] == ["madhya-pradesh__bhopal"]


def test_ward_names_from_numbers():
    wards = {"features": [{"properties": {"ward_no": 12}, "geometry": _SQ}, {"properties": {"name": "7"}, "geometry": _SQ}]}
    ids = [f["properties"]["area_id"] for f in normalize_collection(wards, "ward", "madhya-pradesh__bhopal")["features"]]
    assert ids == ["madhya-pradesh__bhopal__ward-12", "madhya-pradesh__bhopal__ward-7"]


def _frame():
    df, _, _ = demo()
    from app.ml.pipeline import prepare_frame
    return with_repeat_flags(add_area_ids(prepare_frame(df)))


def test_aggregation_matches_raw_counts():
    d = _frame()
    rows = aggregate(d, "state")
    assert sum(r["total"] for r in rows) == len(d)
    for r in rows:
        assert r["resolved"] + r["open"] + r["reopened"] == r["total"]
        assert r["repeat_rate"] == round(r["repeat"] / r["total"], 4)
    mp = next(r for r in rows if r["area_id"] == "madhya-pradesh")
    assert mp["total"] == int((d["state"] == "Madhya Pradesh").sum())


def test_district_parent_scoping():
    d = _frame()
    rows = aggregate(d, "district", "madhya-pradesh")
    assert rows and all(r["area_id"].startswith("madhya-pradesh__") for r in rows)
    assert {r["name"] for r in rows} <= {"Bhopal", "Indore", "Gwalior", "Jabalpur", "Ujjain", "Sagar"}


def test_classify_is_data_driven_and_monotonic():
    rows = [{"total": 50, "repeat_rate": x} for x in (0.1, 0.3, 0.5, 0.7, 0.9, 0.95)] + [{"total": 2, "repeat_rate": 1.0}]
    out, legend = classify(rows)
    order = ["Low", "Moderate", "High", "Critical"]
    idx = [order.index(r["risk_class"]) for r in out[:-1]]
    assert idx == sorted(idx) and out[-1]["risk_class"] == "Insufficient data"
    assert "quartiles" in legend["method"] and len(legend["breaks"]) == 3
    assert out[0]["risk_class"] in ("Low", "Moderate")


def test_classify_absolute_floor_and_fallback():
    out, legend = classify([{"total": 20, "repeat_rate": 0.1}, {"total": 20, "repeat_rate": 0.1}])
    assert "fallback" in legend["method"] and out[0]["risk_class"] == "Low"
    rows = [{"total": 30, "repeat_rate": x} for x in (0.02, 0.03, 0.04, 0.05, 0.06)]
    out, _ = classify(rows)
    assert all(r["risk_class"] in ("Low", "Moderate") for r in out)  # low absolute rates never High/Critical
