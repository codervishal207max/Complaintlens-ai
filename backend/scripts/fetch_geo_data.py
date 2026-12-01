"""Download PUBLIC administrative boundaries and prepare them for the hotspot map.

Source: geoBoundaries (gbOpen, CC BY 4.0) - https://www.geoboundaries.org
  ADM1 = states / union territories, ADM2 = districts. The API returns download URLs for GeoJSON.
Districts do not carry a state attribute in geoBoundaries, so each district is assigned to the state polygon that
contains its representative point (nearest state as fallback). Nothing is drawn or invented by this project.

Usage (from backend/, needs internet + `pip install shapely`):
  python -m scripts.fetch_geo_data                     # states + districts -> dataset/geo/
  python -m scripts.fetch_geo_data --import-ward-file my_wards.geojson --state "Madhya Pradesh" --district Bhopal
"""
import argparse
import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "dataset" / "geo"
API = "https://www.geoboundaries.org/api/current/gbOpen/IND/{lvl}/"


def get_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "complaintlens-ai/1.0"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)


def _round(c, nd=4):
    return round(c, nd) if isinstance(c, float) else [_round(x, nd) for x in c]


def fetch_level(lvl: str):
    meta = get_json(API.format(lvl=lvl))
    meta = meta[0] if isinstance(meta, list) else meta
    url = meta.get("simplifiedGeometryGeoJSON") or meta["gjDownloadURL"]
    print(f"{lvl}: downloading {url}")
    return get_json(url), meta


def build_states_and_districts():
    from shapely.geometry import shape
    from shapely.prepared import prep
    st_fc, st_meta = fetch_level("ADM1")
    di_fc, di_meta = fetch_level("ADM2")
    states = []
    for f in st_fc["features"]:
        name = (f.get("properties") or {}).get("shapeName")
        if name and f.get("geometry"):
            g = shape(f["geometry"])
            states.append((name, g, prep(g), f["geometry"]))
    out_states = [{"type": "Feature", "properties": {"name": n}, "geometry": {**geom, "coordinates": _round(geom["coordinates"])}}
                  for n, _, _, geom in states]
    out_districts, orphan = [], 0
    for f in di_fc["features"]:
        name = (f.get("properties") or {}).get("shapeName")
        if not name or not f.get("geometry"):
            continue
        rp = shape(f["geometry"]).representative_point()
        owner = next((n for n, _, p, _ in states if p.contains(rp)), None)
        if owner is None:
            orphan += 1
            owner = min(states, key=lambda s: s[1].distance(rp))[0]
        geom = f["geometry"]
        out_districts.append({"type": "Feature", "properties": {"name": name, "state": owner},
                              "geometry": {**geom, "coordinates": _round(geom["coordinates"])}})
    print(f"states: {len(out_states)}, districts: {len(out_districts)} ({orphan} assigned to nearest state)")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "india_states.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": out_states}), encoding="utf-8")
    (OUT / "india_districts.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": out_districts}), encoding="utf-8")
    keep = lambda m: {k: m.get(k) for k in ("boundaryLicense", "boundarySource", "boundaryYearRepresented", "boundaryName", "gjDownloadURL", "simplifiedGeometryGeoJSON")}
    (OUT / "SOURCES.json").write_text(json.dumps({
        "provider": "geoBoundaries (gbOpen)", "website": "https://www.geoboundaries.org", "retrieved": date.today().isoformat(),
        "states": keep(st_meta), "districts": keep(di_meta),
        "note": "Boundaries are shown as published by geoBoundaries and may differ from official Survey of India depictions.",
    }, indent=2), encoding="utf-8")


def import_ward_file(path: str, state: str, district: str):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from app.utils.geo_utils import normalize_collection, slug, state_slug
    did = f"{state_slug(state)}__{slug(district)}"
    fc = normalize_collection(json.loads(Path(path).read_text(encoding="utf-8")), "ward", did)
    if not fc["features"]:
        raise SystemExit("No usable ward features (need a name or ward_no property and a geometry).")
    (OUT / "wards").mkdir(parents=True, exist_ok=True)
    dest = OUT / "wards" / f"{did}.geojson"
    dest.write_text(json.dumps(fc), encoding="utf-8")
    print(f"wrote {dest} with {len(fc['features'])} wards. Ward names must match the complaint 'ward' values (e.g. 'Ward 12').")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--import-ward-file")
    ap.add_argument("--state")
    ap.add_argument("--district")
    a = ap.parse_args()
    if a.import_ward_file:
        if not (a.state and a.district):
            raise SystemExit("--state and --district are required with --import-ward-file")
        import_ward_file(a.import_ward_file, a.state, a.district)
    else:
        build_states_and_districts()
