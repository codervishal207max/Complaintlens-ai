"""API integration tests (require fastapi + httpx). Uses a temp SQLite DB and the TF-IDF backend."""
import os
import tempfile

import pytest

_tmp = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/test.db"
os.environ["EMBEDDING_BACKEND"] = "tfidf"
os.environ["GEMINI_API_KEY"] = ""
os.environ["FIREBASE_ADMIN_UIDS"] = "test-user"

# TEST-ONLY boundary fixtures (tiny squares) - the real app reads public GeoJSON from dataset/geo/.
import json  # noqa: E402

_geo = os.path.join(_tmp, "geo")
os.makedirs(_geo)
_SQ = {"type": "Polygon", "coordinates": [[[0, 0], [0, 1], [1, 1], [1, 0], [0, 0]]]}
with open(os.path.join(_geo, "india_states.geojson"), "w") as _f:
    json.dump({"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"name": "Madhya Pradesh"}, "geometry": _SQ}]}, _f)
with open(os.path.join(_geo, "india_districts.geojson"), "w") as _f:
    json.dump({"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"name": "Bhopal", "state": "Madhya Pradesh"}, "geometry": _SQ}]}, _f)
os.environ["GEO_DIR"] = _geo

from fastapi.testclient import TestClient  # noqa: E402
from firebase_admin import auth, exceptions  # noqa: E402

from app.main import app  # noqa: E402
from app.core import firebase_auth  # noqa: E402
from app.core.firebase_auth import require_current_user  # noqa: E402


@pytest.fixture(scope="module")
def client():
    app.dependency_overrides[require_current_user] = lambda: {
        "uid": "test-user", "email": "test@example.com", "email_verified": True,
    }
    with TestClient(app) as c:
        r = c.post("/api/v1/uploads/load-demo")
        assert r.status_code == 200, r.text
        yield c
    app.dependency_overrides.pop(require_current_user, None)


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_api_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["docs"] == "/docs"
    assert response.json()["health"] == "/health"


def test_api_requires_authentication(client):
    test_user = app.dependency_overrides.pop(require_current_user)
    try:
        response = client.get("/api/v1/dashboard/stats")
        assert response.status_code == 401
    finally:
        app.dependency_overrides[require_current_user] = test_user


def test_invalid_firebase_token_is_rejected(client, monkeypatch):
    test_user = app.dependency_overrides.pop(require_current_user)

    def reject_token(*args, **kwargs):
        raise exceptions.InvalidArgumentError("Invalid token")

    monkeypatch.setattr(firebase_auth, "_firebase_app", lambda: object())
    monkeypatch.setattr(auth, "verify_id_token", reject_token)
    try:
        response = client.get("/api/v1/dashboard/stats", headers={"Authorization": "Bearer invalid"})
        assert response.status_code == 401
    finally:
        app.dependency_overrides[require_current_user] = test_user


def test_firebase_certificate_fetch_error_is_service_unavailable(client, monkeypatch):
    test_user = app.dependency_overrides.pop(require_current_user)

    def fail_to_fetch_certificates(*args, **kwargs):
        raise auth.CertificateFetchError("Certificate service unavailable", Exception("network failure"))

    monkeypatch.setattr(firebase_auth, "_firebase_app", lambda: object())
    monkeypatch.setattr(auth, "verify_id_token", fail_to_fetch_certificates)
    try:
        response = client.get("/api/v1/dashboard/stats", headers={"Authorization": "Bearer token"})
        assert response.status_code == 503
    finally:
        app.dependency_overrides[require_current_user] = test_user


def test_regular_user_cannot_mutate_shared_workspace(client):
    test_user = app.dependency_overrides[require_current_user]
    app.dependency_overrides[require_current_user] = lambda: {
        "uid": "regular-user", "email": "regular@example.com", "email_verified": True,
    }
    try:
        response = client.post("/api/v1/uploads/process")
        assert response.status_code == 403
    finally:
        app.dependency_overrides[require_current_user] = test_user


def test_dashboard_numbers_are_computed(client):
    s = client.get("/api/v1/dashboard/stats").json()
    t = s["totals"]
    assert t["total"] == t["resolved"] + t["open"] + t["reopened"] > 1000
    f = client.get("/api/v1/dashboard/stats", params={"district": "Bhopal"}).json()
    assert f["totals"]["total"] < t["total"]


def test_complaints_pagination_and_validation(client):
    r = client.get("/api/v1/complaints", params={"page": 1, "page_size": 5}).json()
    assert len(r["items"]) == 5 and r["total"] > 1000
    assert client.get("/api/v1/complaints", params={"page_size": 1000}).status_code == 422
    assert client.get("/api/v1/complaints/NOPE").status_code == 404


def test_create_complaint_predicts_and_finds_similar(client):
    total_before = client.get("/api/v1/dashboard/stats").json()["totals"]["total"]
    r = client.post("/api/v1/complaints", json={"description": "Paani nahi aa raha hai", "district": "Bhopal",
                                                "ward": "Ward 3", "is_synthetic": True})
    assert r.status_code == 201
    b = r.json()
    assert b["prediction"]["category"] == "water_supply" and "disclaimer" in b
    tracking_id = b["complaint"]["ref_id"]
    assert tracking_id.startswith("CL-") and len(tracking_id) == 35
    assert b["complaint"]["is_synthetic"] is True
    assert "description" not in b["complaint"]
    tracking = client.get(f"/api/v1/complaints/{tracking_id}/status")
    assert tracking.status_code == 200
    assert tracking.json()["status"] == "Open"
    assert "description" not in tracking.json()

    test_user = app.dependency_overrides[require_current_user]
    app.dependency_overrides[require_current_user] = lambda: {
        "uid": "another-user", "email": "other@example.com", "email_verified": True,
    }
    try:
        assert client.get(f"/api/v1/complaints/{tracking_id}/status").status_code == 404
    finally:
        app.dependency_overrides[require_current_user] = test_user

    assert client.get("/api/v1/dashboard/stats").json()["totals"]["total"] == total_before
    assert client.get("/api/v1/complaints/NOPE/status").status_code == 404
    assert client.post("/api/v1/complaints", json={"description": "x", "district": "B", "ward": "1"}).status_code == 422


def test_clusters_root_cause_recommendation_flow(client):
    cl = client.get("/api/v1/clusters").json()
    assert cl["total"] >= 10
    cid = cl["items"][0]["id"]
    d = client.get(f"/api/v1/clusters/{cid}").json()
    assert d["root_cause"]["hypothesis"] and d["recommendation"]["recommended_action"]
    a = client.post(f"/api/v1/root-cause/{cid}/analyze").json()
    assert a["source"] == "rules"  # no API key -> deterministic fallback still works
    assert client.get(f"/api/v1/root-cause/{cid}/review").json() is None
    reviewed = client.post(f"/api/v1/root-cause/{cid}/review", json={
        "decision": "accepted", "note": "Evidence checked; call 9876543210 for details."
    })
    assert reviewed.status_code == 201
    assert reviewed.json()["identity_verified"] is False
    assert "9876543210" not in reviewed.json()["note"]
    assert reviewed.json()["hypothesis_snapshot"] == a["hypothesis"]
    assert client.post(f"/api/v1/root-cause/{cid}/review", json={"decision": "needs_revision"}).status_code == 201
    review_metrics = client.get("/api/v1/dashboard/evaluation").json()["requires_human_review_or_deployment"]["root_cause_review_acceptance"]
    assert review_metrics["reviewed"] == 1 and review_metrics["needs_revision"] == 1
    assert review_metrics["acceptance_rate"] == 0
    assert client.post(f"/api/v1/root-cause/{cid}/review", json={"decision": "approve"}).status_code == 422
    assert client.post(f"/api/v1/recommendations/generate/{cid}").status_code == 200


def test_intervention_lifecycle_and_impact(client):
    cid = client.get("/api/v1/clusters").json()["items"][0]["id"]
    body = {"cluster_id": cid, "intervention_type": "Inspection", "description": "Inspect pipeline section",
            "department": "Public Health Engineering", "action_date": "2026-09-01"}
    r = client.post("/api/v1/interventions", json=body)
    assert r.status_code == 201
    iid = r.json()["id"]
    assert client.patch(f"/api/v1/interventions/{iid}/status", json={"status": "Verified"}).json()["status"] == "Verified"
    imp = client.get(f"/api/v1/interventions/{iid}/impact").json()
    assert "caveat" in imp and "windows" in imp
    bad = dict(body, cluster_id="CL-NOPE")
    assert client.post("/api/v1/interventions", json=bad).status_code == 404


def test_upload_rejects_bad_files(client):
    assert client.post("/api/v1/uploads/csv", files={"file": ("x.txt", b"a", "text/plain")}).status_code == 400
    r = client.post("/api/v1/uploads/csv", files={"file": ("x.csv", b"foo,bar\n1,2\n", "text/csv")})
    assert r.status_code == 422


# ----------------------------------------------------------------------------- geo module
def test_geo_boundaries_and_unavailable_states(client):
    st = client.get("/api/v1/geo/states").json()
    assert st["available"] and [f["properties"]["area_id"] for f in st["features"]] == ["madhya-pradesh"]
    d = client.get("/api/v1/geo/districts/madhya-pradesh").json()
    assert d["available"] and d["features"][0]["properties"]["area_id"] == "madhya-pradesh__bhopal"
    assert client.get("/api/v1/geo/districts/maharashtra").json()["available"] is False
    w = client.get("/api/v1/geo/wards/madhya-pradesh__bhopal").json()
    assert w["available"] is False and "not available" in w["message"]
    assert client.get("/api/v1/geo/wards/BAD ID").status_code == 422


def test_geo_stats_computed_from_database(client):
    total = client.get("/api/v1/dashboard/stats").json()["totals"]["total"]
    r = client.get("/api/v1/geo/complaint-stats", params={"level": "state"}).json()
    assert sum(a["total"] for a in r["areas"]) == total
    assert any(u["area_id"] == "maharashtra" for u in r["unmapped"])  # data without a boundary is reported, not dropped
    assert r["legend"]["breaks"] and all("risk_class" in a for a in r["areas"])
    mp = next(a for a in r["areas"] if a["area_id"] == "madhya-pradesh")
    assert mp["resolved"] + mp["open"] + mp["reopened"] == mp["total"]
    dist = client.get("/api/v1/geo/complaint-stats", params={"level": "district", "parent": "madhya-pradesh"}).json()
    assert sum(a["total"] for a in dist["areas"]) == mp["total"]
    assert client.get("/api/v1/geo/complaint-stats", params={"level": "district"}).status_code == 422


def test_geo_filters_update_results(client):
    base = client.get("/api/v1/geo/complaint-stats", params={"level": "state"}).json()["areas"]
    f = client.get("/api/v1/geo/complaint-stats", params={"level": "state", "category": "drainage"}).json()["areas"]
    assert sum(a["total"] for a in f) < sum(a["total"] for a in base)
    assert client.get("/api/v1/geo/complaint-stats", params={"status": "Bogus"}).status_code == 422


def test_geo_hotspots_and_area_analysis(client):
    h = client.get("/api/v1/geo/hotspots").json()
    assert h["total"] > 0 and h["hotspots"][0]["risk_score"] >= h["hotspots"][-1]["risk_score"]
    a = client.get("/api/v1/geo/area/madhya-pradesh/analysis").json()
    assert a["stats"]["total"] > 0 and a["hotspots"]
    top = a["hotspots"][0]
    assert top["root_cause_is_hypothesis"] and top["recommendation"] and "probable_root_cause" in top
    assert "hypotheses" in a["disclaimer"] and a["synthetic_data"] is True
    empty = client.get("/api/v1/geo/area/goa/analysis").json()
    assert empty["stats"]["total"] == 0 and empty["hotspots"] == []
    assert client.get("/api/v1/geo/area/a__b__c__d/analysis").status_code == 422


def test_geo_india_summary(client):
    s = client.get("/api/v1/geo/india").json()
    assert s["availability"]["states"] and s["totals"]["total"] > 0 and s["synthetic_data"] is True
