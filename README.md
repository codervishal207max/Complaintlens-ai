# ComplaintLens AI

**Grievance Root-Cause Intelligence & Repeat-Complaint Prevention**

ComplaintLens AI helps public service teams find recurring complaint patterns, examine possible causes, and track preventive actions. Its goal is to help prevent repeat complaints, not just classify tickets.

> **Important:** This is a decision-support prototype. Root causes are hypotheses for human review, not confirmed findings. Bundled data, including the Bhopal demo, is synthetic—not official complaint data. Do not use the system for automated adverse decisions or to rank or blame people.

## What it does

- **Dashboard:** View complaint totals, resolution status, repeat rates, trends, and department/category breakdowns.
- **Hotspot map:** Explore complaint records by area using the active dataset.
- **Complaint analysis:** Review complaints, similar records, categories, urgency, and recurring clusters.
- **Root-cause review:** Examine evidence-backed hypotheses and record whether a hypothesis is accepted, rejected, or needs revision.
- **Preventive actions:** Record proposed interventions and monitor complaint recurrence over time.
- **Demo submission and tracking:** Register a fictional complaint, receive an opaque tracking ID, and check its status in the app. It is not sent to a government office.
- **CSV processing:** Upload de-identified records and run the analytics.

## How it works

1. Load the synthetic demo or upload a de-identified CSV.
2. Clean complaint text and attempt to redact common personal-data patterns.
3. Analyze complaint categories, similarities, and recurring clusters.
4. Calculate repeat and resolution indicators from the available records.
5. Present possible root causes for a human to review.
6. Track preventive actions and monitor later recurrence.

Redaction is best-effort and may miss personal information. Remove identifying details before uploading data.

## Run locally

Requirements: Python 3.10+ and Node.js 20+.

Start the backend from the repository root:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m scripts.seed
uvicorn app.main:app --reload
```

In a second terminal, start the frontend:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The introduction is at `/` and the dashboard is at `/dashboard`. The API is at `http://localhost:8000`; interactive API documentation is at `/docs`.

The frontend uses `http://localhost:8000` by default. Set `VITE_API_URL` in `frontend/.env` to use a different API URL. Alternatively, `docker compose up --build` starts the database and backend; run the frontend separately.

## Authentication setup

The dashboard uses Firebase Authentication for email/password sign-up and Google sign-in. In Firebase Console, create a project, enable **Email/Password** and **Google** sign-in providers, and add your Vercel domain (plus `localhost` for local development) to authorized domains.

- Set `FIREBASE_SERVICE_ACCOUNT_JSON` on the backend (Render) to the Firebase service-account JSON. Keep it secret; never place it in frontend configuration or commit it.
- Set `VITE_FIREBASE_API_KEY`, `VITE_FIREBASE_AUTH_DOMAIN`, `VITE_FIREBASE_PROJECT_ID`, and `VITE_FIREBASE_APP_ID` in Vercel or `frontend/.env` using the Firebase web-app config.
- Email/password accounts must verify their email before using the dashboard.

Self-signup is enabled, but all signed-in users share the same demo workspace. Authentication does not create per-user data isolation or verify government/department roles. Use synthetic data only.

## Uploading data

Use the **Dataset & Processing** page to load the demo or upload a CSV. Required columns:

```text
description,district,ward,complaint_date
```

Optional columns: `complaint_id`, `state`, `language`, `department`, `category`, `status`, `resolution_date`, `resolution_action`, `reopen_count`, and `is_synthetic`.

Use one complaint per row, ISO dates (`YYYY-MM-DD`), aggregated location names, and no personal data. Uploads are limited to 10 MB and 20,000 rows.

### Bhopal demo data

[`frontend/public/bhopal-synthetic-demo.csv`](frontend/public/bhopal-synthetic-demo.csv) contains generated complaints for eight Bhopal localities. Every row is marked `is_synthetic=true`; this is not real resident or government data. Regenerate it with:

```powershell
python dataset/scripts/generate_bhopal_demo.py
```

## Map data

The map uses OpenStreetMap for maps and place search. Searching for a place finds its location; it does **not** retrieve complaints for that city. Complaint counts come only from the active dataset, so its area names need to match the complaint records.

State and district boundary files are optional. To fetch them:

```powershell
cd backend
pip install shapely
python -m scripts.fetch_geo_data
```

Ward boundaries are optional too. See [Geographic data](docs/geo_data.md). Map data and complaint records are separate: actual grievance data requires an authorized or suitable public source.

## Configuration

Optional backend settings can be provided in `backend/.env`:

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | Database connection; SQLite is the local default, PostgreSQL is supported. |
| `CORS_ORIGINS` | Allowed frontend origins. |
| `EMBEDDING_BACKEND` | Select `auto`, `sentence-transformers`, or `tfidf`. |
| `GEMINI_API_KEY` | Optional key for AI-generated explanations. |
| `FIREBASE_SERVICE_ACCOUNT_JSON` | Required for authenticated API requests; secret service-account JSON. |
| `FIREBASE_ADMIN_UIDS` | Comma-separated Firebase UIDs allowed to upload, replace, and process shared demo data or record officer actions. Leave empty to deny shared-data mutations. |
| `GEO_DIR` | Location of geographic boundary files. |

Keep service-account credentials and API secrets on the backend; the frontend only receives the Firebase web-app config.
To allow your account to manage the shared demo dataset, copy the full Profile ID shown in the app and add it to `FIREBASE_ADMIN_UIDS` in Render. This is a backend-only allowlist; do not put it in frontend variables.

For local Docker Compose, set a unique, URL-safe `POSTGRES_PASSWORD` in an untracked project-root `.env` file before starting the stack. Compose intentionally fails if it is missing, and PostgreSQL is bound to localhost only. Use a managed database and private networking for deployment.

## Tests and build

```powershell
cd backend
pytest -q

cd ..\frontend
npm run typecheck
npm run build
```

## Limitations

- Demo data is synthetic, so its results do not establish real-world model accuracy.
- Complaint and repeat metrics reflect only the records currently loaded.
- Root-cause suggestions are hypotheses; human review is required.
- Firebase verifies user accounts, but doesn't establish government/department affiliation. Sign-ups are open. Everyone can read the clearly labeled synthetic analytics; only UIDs listed in `FIREBASE_ADMIN_UIDS` can change shared datasets or record officer actions. Demo submissions are stored separately per Firebase UID, and their description text is not retained.
- Demo submissions are not connected to a government grievance system. Their descriptions are used for classification but not retained; minimal tracking metadata is private to the submitting Firebase UID. New demo records start as Open and this prototype has no official status-update workflow.
- PII redaction is best-effort. Uploads must already be de-identified.
- Searching a location does not fetch complaint data, and map detail depends on available boundaries and matching area names.
- Before/after intervention comparisons show association, not proof of causation.

For a real pilot, use authorized, representative, de-identified data and agree on baseline measures with the participating department.

## Further reading

- [API documentation](docs/api_documentation.md)
- [Architecture](docs/architecture.md)
- [ML pipeline](docs/ml_pipeline.md)
- [Data dictionary](docs/data_dictionary.md)
- [Demo workflow](docs/demo_workflow.md)
- [Geographic data](docs/geo_data.md)
