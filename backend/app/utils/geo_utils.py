"""Boundary-file helpers (pure Python). Boundaries come from public GeoJSON files - nothing is hardcoded here."""
import re

STATE_ALIASES = {
    "orissa": "odisha", "uttaranchal": "uttarakhand", "nct-of-delhi": "delhi", "delhi-nct": "delhi",
    "jammu-and-kashmir": "jammu-and-kashmir", "jammu-kashmir": "jammu-and-kashmir", "pondicherry": "puducherry",
    "dadra-and-nagar-haveli-and-daman-and-diu": "dadra-and-nagar-haveli-and-daman-and-diu",
    "andaman-nicobar": "andaman-and-nicobar-islands", "telengana": "telangana",
}
NAME_KEYS = {
    "state": ["name", "shapeName", "st_nm", "ST_NM", "STATE", "NAME_1", "state_name"],
    "district": ["name", "shapeName", "district", "DISTRICT", "NAME_2", "dtname", "district_name"],
    "ward": ["name", "ward_name", "Ward_Name", "WARD_NAME", "ward", "Ward", "WARD"],
}
STATE_KEYS = ["state", "st_nm", "ST_NM", "STATE", "NAME_1", "state_name"]
WARD_NO_KEYS = ["ward_no", "Ward_No", "WARD_NO", "ward_num", "WARD_NUM", "ward_number"]


def slug(s: str | None) -> str:
    s = (s or "").strip().lower().replace("&", "and")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def state_slug(s: str | None) -> str:
    x = slug(s)
    return STATE_ALIASES.get(x, x)


def _first(props: dict, keys: list[str]):
    for k in keys:
        v = props.get(k)
        if v not in (None, ""):
            return v
    return None


def feature_name(props: dict, level: str) -> str | None:
    name = _first(props, NAME_KEYS[level])
    if name is None and level == "ward":
        no = _first(props, WARD_NO_KEYS)
        name = f"Ward {int(float(no))}" if no is not None and str(no).replace(".", "", 1).isdigit() else None
    if name is not None and level == "ward" and str(name).strip().isdigit():
        name = f"Ward {int(str(name).strip())}"
    return str(name).strip() if name is not None else None


def normalize_collection(fc: dict, level: str, parent_id: str | None = None) -> dict:
    """Return a slim FeatureCollection whose features carry area_id/name/level.
    - state: area_id = state slug
    - district: only features of `parent_id` (state slug); area_id = '<state>__<district>'
    - ward: file is per-district; area_id = '<district_id>__<ward>'"""
    out = []
    for f in fc.get("features", []):
        props = f.get("properties") or {}
        name = feature_name(props, level)
        geom = f.get("geometry")
        if not name or not geom:
            continue  # skip features we cannot identify; never invent names
        if level == "state":
            aid = state_slug(name)
        elif level == "district":
            st = state_slug(str(_first(props, STATE_KEYS) or ""))
            if parent_id and st != parent_id:
                continue
            aid = f"{st}__{slug(name)}"
        else:
            aid = f"{parent_id}__{slug(name)}"
        out.append({"type": "Feature", "geometry": geom,
                    "properties": {"area_id": aid, "name": name, "level": level, "parent_id": parent_id}})
    return {"type": "FeatureCollection", "features": out}
