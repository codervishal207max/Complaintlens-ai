from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi import Path as PathParam
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services import geo_service as svc

router = APIRouter(prefix="/geo", tags=["geo"])
AREA = r"^[a-z0-9-]+(__[a-z0-9-]+){0,2}$"


def geo_filters(department: str | None = Query(None, max_length=120), category: str | None = Query(None, max_length=60),
                status: str | None = Query(None, pattern="^(Open|Resolved|Reopened)$"),
                date_from: date | None = None, date_to: date | None = None,
                min_repeat_rate: float | None = Query(None, ge=0, le=1)) -> svc.GeoFilters:
    return svc.GeoFilters(department, category, status, date_from, date_to, min_repeat_rate)


def _boundary(fc, response: Response, what: str):
    response.headers["Cache-Control"] = "public, max-age=3600"
    if fc is None:
        return {"available": False, "type": "FeatureCollection", "features": [],
                "message": f"{what} boundary data is not available on this server. See docs/geo_data.md."}
    if not fc["features"]:
        return {"available": False, "type": "FeatureCollection", "features": [],
                "message": f"No {what} boundaries found for this selection."}
    return {"available": True, **fc}


@router.get("/india")
def india(f: svc.GeoFilters = Depends(geo_filters), db: Session = Depends(get_db)):
    """National summary, boundary availability and data-quality notes (unmapped / missing locations)."""
    return svc.india_summary(db, f)


@router.get("/states")
def states(response: Response):
    return _boundary(svc.states_geojson(), response, "State")


@router.get("/districts/{state_id}")
def districts(response: Response, state_id: str = PathParam(pattern=r"^[a-z0-9-]+$")):
    return _boundary(svc.districts_geojson(state_id), response, "District")


@router.get("/wards/{district_id}")
def wards(response: Response, district_id: str = PathParam(pattern=r"^[a-z0-9-]+__[a-z0-9-]+$")):
    """Ward boundaries exist only where a ward GeoJSON was provided; otherwise `available: false`."""
    return _boundary(svc.wards_geojson(district_id), response, "Ward")


@router.get("/complaint-stats")
def complaint_stats(level: str = Query("state", pattern="^(state|district|ward)$"), parent: str | None = Query(None, pattern=AREA),
                    f: svc.GeoFilters = Depends(geo_filters), db: Session = Depends(get_db)):
    try:
        return svc.complaint_stats(db, f, level, parent)
    except ValueError as exc:
        raise HTTPException(422, str(exc))


@router.get("/hotspots")
def hotspots(level: str = Query("state", pattern="^(state|district|ward)$"), parent: str | None = Query(None, pattern=AREA),
             limit: int = Query(200, ge=1, le=1000), f: svc.GeoFilters = Depends(geo_filters),
             db: Session = Depends(get_db)):
    return svc.hotspots(db, f, level, parent, limit)


@router.get("/area/{area_id}/analysis")
def area_analysis(area_id: str = PathParam(pattern=AREA), f: svc.GeoFilters = Depends(geo_filters),
                  db: Session = Depends(get_db)):
    try:
        return svc.area_analysis(db, f, area_id)
    except ValueError as exc:
        raise HTTPException(400, str(exc))
