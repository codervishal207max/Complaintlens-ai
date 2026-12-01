# Data Dictionary

**All bundled data is SYNTHETIC demo data. It is not official Madhya Pradesh or any government data.**

## CSV (`dataset/raw/synthetic_grievances.csv`)
| Column | Type | Description |
|---|---|---|
| complaint_id | string | `DEMO-00001` style synthetic ID |
| description | text | Complaint in Hindi, English or Hinglish (PII-redacted on import) |
| language | string | English / Hindi / Hinglish |
| department | string | Responsible demo department |
| category | string | water_supply, streetlight, road_damage, garbage_collection, drainage, electricity, document_delay |
| state | string | State name (synthetic demo uses real state names) |
| district, ward | string | Aggregated location only (no addresses); ward labels are synthetic |
| complaint_date | date | ISO date |
| status | enum | Open / Resolved / Reopened |
| resolution_date | date | Empty if unresolved |
| resolution_action | string | Temporary-type (e.g. "Pothole patched") or permanent-type (e.g. "Road relaid") |
| reopen_count | int | Times reopened |
| is_synthetic | bool | Always `true` |

Upload requirements: `description, district, ward, complaint_date` (others optional, incl. `state` - needed for the map; category/department are predicted if absent).

## Database tables
departments, service_categories, complaints (indexed by district/ward/category/date/status), clusters, cluster_evidence,
root_cause_reports, recommendations, interventions, intervention_monitoring, analysis_logs (audit of analytical decisions).
Generate Postgres DDL: `python -m scripts.export_schema` (from `backend/`).
