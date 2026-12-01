Boundary files are NOT bundled (they are large public datasets). Fetch them with:

    cd backend && pip install shapely && python -m scripts.fetch_geo_data

Expected files: `india_states.geojson`, `india_districts.geojson` (district features carry a `state` property),
optional `wards/<state-slug>__<district-slug>.geojson`, and `SOURCES.json` (attribution written by the script).
See docs/geo_data.md.
