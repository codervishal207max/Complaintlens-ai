# API (prefix `/api/v1`; interactive docs at `/docs`, OpenAPI at `/openapi.json`)

| Method | Path | Purpose |
|---|---|---|
| GET | / (root) | API status with links to `/docs` and `/health` |
| GET | /health | Health + LLM/embedding status |
| GET | /dashboard/stats | Totals, distributions, trend, alerts (filters: date_from, date_to, department, district, category) |
| GET | /dashboard/filters | Filter options |
| GET | /dashboard/evaluation | Evaluation metrics (synthetic caveats) |
| GET/POST | /complaints | List (pagination, search, filters) / create with prediction + similar |
| GET | /complaints/{ref_id} | Detail + similar complaints |
| GET | /complaints/{ref_id}/status | Minimal status lookup for a demo tracking ID |
| PATCH | /complaints/{ref_id}/category | Officer correction |
| POST | /complaints/similar | Semantic search by text |
| GET | /clusters, /clusters/{id} | Clusters; detail with evidence, root cause, recommendation |
| GET | /root-cause/{id} | Stored report |
| POST | /root-cause/{id}/analyze | LLM explanation (falls back to rules) |
| GET | /root-cause/{id}/review | Latest human review for a hypothesis |
| POST | /root-cause/{id}/review | Record accepted / rejected / needs-revision feedback and a note |
| GET | /recommendations | List (priority filter) |
| POST | /recommendations/generate/{id} | Regenerate for a cluster |
| POST/GET | /interventions | Create / list |
| PATCH | /interventions/{id}/status | Update status / verification notes |
| GET | /interventions/{id}/impact | 30/60-day before/after |
| POST | /uploads/csv | Validate + import (+ auto process) |
| POST | /uploads/process | Run the analytics pipeline |
| POST | /uploads/load-demo | Load synthetic demo data |
| GET | /geo/india, /geo/states, /geo/districts/{id}, /geo/wards/{id}, /geo/complaint-stats, /geo/hotspots, /geo/area/{id}/analysis | Hotspot map - see docs/geo_data.md |
All `/api/v1/*` endpoints require a valid Firebase ID token in `Authorization: Bearer <token>`; email/password users must verify their email. `/health` is public. Shared dataset uploads/processing, officer reviews, category corrections, recommendations, and interventions require a UID listed in the backend-only `FIREBASE_ADMIN_UIDS` setting; an empty allowlist denies these writes. Errors: 400/413/415/422 validation, 401 missing/invalid token, 403 unverified email or non-admin write, 404 not found, 500 generic (details only in server logs).

Review feedback stores a snapshot of the hypothesis and redacts common PII patterns in notes. Reviews are append-only;
the evaluation endpoint reports each cluster's latest review, so re-reviewing a cluster does not inflate the denominator.
Firebase verifies account authentication and email, but does not verify a reviewer's government or departmental authority. Verified sign-ups can read the shared synthetic analytics; shared-data changes are restricted to configured admin UIDs. Feedback must not be treated as official sign-off.
CSV text also receives best-effort regex redaction for common PII patterns; upload only de-identified data and manually verify redaction.
Demo submissions receive opaque tracking IDs and are stored separately for the signed-in Firebase UID; the description is used for classification but is not retained. Only the owner can look up the submission. There is no government-system integration or official status-update workflow. The status endpoint returns the current stored status only. Submit fictional examples only.
