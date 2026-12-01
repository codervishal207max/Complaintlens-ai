from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.firebase_auth import require_admin_user
from app.models import Intervention
from app.repositories.intervention_repository import list_interventions
from app.schemas.intervention import InterventionCreate, InterventionOut, StatusUpdate
from app.services import intervention_service as svc

router = APIRouter(prefix="/interventions", tags=["interventions"])


@router.post("", response_model=InterventionOut, status_code=201)
def create(body: InterventionCreate, _admin: dict = Depends(require_admin_user), db: Session = Depends(get_db)):
    try:
        return svc.create(db, body.model_dump())
    except LookupError:
        raise HTTPException(404, "Cluster not found")


@router.get("", response_model=list[InterventionOut])
def list_all(cluster_id: str | None = None, db: Session = Depends(get_db)):
    return list_interventions(db, cluster_id)


@router.patch("/{iid}/status", response_model=InterventionOut)
def update_status(iid: int, body: StatusUpdate, _admin: dict = Depends(require_admin_user),
                  db: Session = Depends(get_db)):
    iv = db.get(Intervention, iid)
    if not iv:
        raise HTTPException(404, "Intervention not found")
    iv.status = body.status
    if body.verification_notes is not None:
        iv.verification_notes = body.verification_notes
    db.commit()
    return iv


@router.get("/{iid}/impact")
def impact(iid: int, db: Session = Depends(get_db)):
    iv = db.get(Intervention, iid)
    if not iv:
        raise HTTPException(404, "Intervention not found")
    return svc.impact_for(db, iv)
