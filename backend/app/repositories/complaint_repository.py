import numpy as np
import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Complaint, Department, ServiceCategory

FRAME_COLS = ["id", "description", "category", "department", "district", "ward", "language", "complaint_date",
              "status", "resolution_date", "resolution_action", "reopen_count", "state", "cluster_id"]


def get_department(db: Session, name: str) -> Department:
    d = db.scalar(select(Department).where(Department.name == name))
    if not d:
        d = Department(name=name)
        db.add(d)
        db.flush()
    return d


def get_category(db: Session, code: str, dept_name: str | None = None) -> ServiceCategory:
    c = db.scalar(select(ServiceCategory).where(ServiceCategory.code == code))
    if not c:
        dept = get_department(db, dept_name) if dept_name else None
        c = ServiceCategory(code=code, name=code.replace("_", " ").title(), department_id=dept.id if dept else None)
        db.add(c)
        db.flush()
    return c


def complaints_frame(db: Session, date_from=None, date_to=None, department=None, district=None,
                     category=None) -> pd.DataFrame:
    q = (select(Complaint.ref_id, Complaint.description, ServiceCategory.code, Department.name, Complaint.district,
                Complaint.ward, Complaint.language, Complaint.complaint_date, Complaint.status,
                Complaint.resolution_date, Complaint.resolution_action, Complaint.reopen_count,
                Complaint.state, Complaint.cluster_id)
         .join(ServiceCategory, Complaint.category_id == ServiceCategory.id, isouter=True)
         .join(Department, Complaint.department_id == Department.id, isouter=True))
    if date_from:
        q = q.where(Complaint.complaint_date >= date_from)
    if date_to:
        q = q.where(Complaint.complaint_date <= date_to)
    if department:
        q = q.where(Department.name == department)
    if district:
        q = q.where(Complaint.district == district)
    if category:
        q = q.where(ServiceCategory.code == category)
    rows = db.execute(q.order_by(Complaint.complaint_date, Complaint.id)).all()
    df = pd.DataFrame(rows, columns=FRAME_COLS)
    df["category"] = df["category"].fillna("unassigned")
    df["department"] = df["department"].fillna("Unassigned")
    return df


def stored_embeddings(db: Session) -> dict[str, np.ndarray]:
    rows = db.execute(select(Complaint.ref_id, Complaint.embedding).where(Complaint.embedding.is_not(None))).all()
    return {r[0]: np.frombuffer(r[1], dtype=np.float32) for r in rows}
