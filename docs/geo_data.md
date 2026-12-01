# Geographic data (AI Grievance Hotspot Map)

## What is real and what is not
- **Boundaries are real public data and are NOT bundled.** Fetch them once (needs internet):
  ```bash
  cd backend && pip install shapely && python -m scripts.fetch_geo_data
  ```
  This downloads **geoBoundaries (gbOpen, CC BY 4.0)** ADM1 (states) and ADM2 (districts) for India via
  `https://www.geoboundaries.org/api/current/gbOpen/IND/ADM1/` and `.../ADM2/`, assigns each district to its state by
  geometry containment, and writes `dataset/geo/india_states.geojson`, `india_districts.geojson` and `SOURCES.json`.
  Boundaries are shown as published by geoBoundaries and may differ from official Survey of India depictions - review before any official use.
- **Ward boundaries are optional.** No verified public ward dataset for the demo cities was found, so none is bundled.
  If you obtain one (e.g. from a municipal corporation), import it:
  ```bash
  python -m scripts.fetch_geo_data --import-ward-file bhopal_wards.geojson --state "Madhya Pradesh" --district Bhopal
  ```
  Ward polygons need a name or `ward_no` property, and the resulting names (`Ward 12`) must match the `ward` values in your complaints.
  Without a ward file the district view says so, draws the district outline with aggregated hotspot markers, and lists ward statistics in a table.
- **Complaints are synthetic.** The demo CSV uses real state/district names but synthetic ward labels ("Ward 1-20") and synthetic complaints.
  They are labelled as demo data in the UI and API (`synthetic_data: true`).
- If boundary files are missing, the map shows a clear message and the ranked statistics table still works. Names in complaint data that
  do not match any boundary (e.g. spelling differences) are reported as "unmapped" instead of being dropped.

## How the numbers are calculated
All statistics come from the complaint database through the existing recurrence logic (`repeat_flags`): a complaint is a *repeat* if it was
reopened or filed within 30 days after an earlier complaint in the same state/district/ward/service was resolved.
Colour classes (Low/Moderate/High/Critical) are **quartiles of the repeat rates of the areas currently shown** (fixed 25/50/75% fallback when
too few areas), areas with fewer than 5 complaints are grey ("Insufficient data"), and areas under 25% are never High/Critical. The legend shows the
actual cut-offs. Filters (department, category, status, date range, minimum repeat rate) recompute everything; the minimum-repeat-rate filter dims
areas below the threshold. Clusters/root causes come from the last processing run; filters decide which of their complaints count.

## API (prefix /api/v1/geo)
| Path | Purpose |
|---|---|
| GET /india | Summary, boundary availability, unmapped areas, missing-location count, synthetic-data flag |
| GET /states | State GeoJSON (`available:false` + message if file missing) |
| GET /districts/{state_id} | District GeoJSON for a state |
| GET /wards/{district_id} | Ward GeoJSON, or `available:false` |
| GET /complaint-stats?level=&parent= | Per-area metrics + risk class + legend |
| GET /hotspots?level=&parent= | Recurring-issue clusters with area ids and root-cause hypothesis |
| GET /area/{area_id}/analysis | Area metrics, category mix, hotspots with evidence, confidence, recommendation |
IDs: state `madhya-pradesh`, district `madhya-pradesh__bhopal`, ward `madhya-pradesh__bhopal__ward-12`.
Common filters: `department, category, status, date_from, date_to, min_repeat_rate (0-1)`.

## Notes
- Base map tiles (OpenStreetMap) need internet; untick "Base map tiles" to use boundaries only (e.g. offline venue).
- Only aggregated counts are exposed; no complaint text or personal data is returned by the geo endpoints.
- Existing databases are upgraded automatically (adds a `state` column); reload the demo data to get states.
