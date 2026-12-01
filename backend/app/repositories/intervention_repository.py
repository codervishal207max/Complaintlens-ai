from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Intervention


def list_interventions(db: Session, cluster_id: str | None = None) -> list[Intervention]:
    q = select(Intervention).order_by(Intervention.action_date.desc())
    if cluster_id:
        q = q.where(Intervention.cluster_id == cluster_id)
    return list(db.scalars(q).all())
