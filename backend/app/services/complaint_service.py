from uuid import uuid4

import numpy as np
import pandas as pd
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.ml.classification.complaint_classifier import CATEGORY_TO_DEPARTMENT, predict_urgency
from app.ml.embeddings.similarity_search import DISCLAIMER, SimilarityIndex
from app.ml.preprocessing.language_processor import detect_language
from app.ml.preprocessing.text_cleaner import clean_text
from app.models import Complaint, Department, ServiceCategory
from app.repositories.complaint_repository import get_category, get_department
from app.services import analytics_service as an


def to_dict(c: Complaint, cat: str | None, dept: str | None) -> dict:
    return {"id": c.id, "ref_id": c.ref_id, "description": c.description, "language": c.language,
            "category": cat, "department": dept, "state": c.state, "district": c.district, "ward": c.ward,
            "complaint_date": c.complaint_date.isoformat(), "status": c.status,
            "resolution_date": c.resolution_date.isoformat() if c.resolution_date else None,
            "resolution_action": c.resolution_action, "reopen_count": c.reopen_count,
            "predicted_category": c.predicted_category, "predicted_confidence": c.predicted_confidence,
            "category_corrected": c.category_corrected, "urgency": c.urgency, "cluster_id": c.cluster_id,
            "is_synthetic": c.is_synthetic}


def _base_query():
    return (select(Complaint, ServiceCategory.code, Department.name)
            .join(ServiceCategory, Complaint.category_id == ServiceCategory.id, isouter=True)
            .join(Department, Complaint.department_id == Department.id, isouter=True))


def list_complaints(db: Session, page: int, page_size: int, search=None, department=None, district=None,
                    category=None, status=None, date_from=None, date_to=None) -> dict:
    q = _base_query()
    if search:
        q = q.where(or_(Complaint.description.ilike(f"%{search}%"), Complaint.ref_id.ilike(f"%{search}%")))
    if department:
        q = q.where(Department.name == department)
    if district:
        q = q.where(Complaint.district == district)
    if category:
        q = q.where(ServiceCategory.code == category)
    if status:
        q = q.where(Complaint.status == status)
    if date_from:
        q = q.where(Complaint.complaint_date >= date_from)
    if date_to:
        q = q.where(Complaint.complaint_date <= date_to)
    total = db.scalar(select(func.count()).select_from(q.subquery()))
    rows = db.execute(q.order_by(Complaint.complaint_date.desc(), Complaint.id.desc())
                      .offset((page - 1) * page_size).limit(page_size)).all()
    return {"items": [to_dict(c, cat, dep) for c, cat, dep in rows], "total": total, "page": page,
            "page_size": page_size}


def get_detail(db: Session, ref_id: str) -> dict | None:
    row = db.execute(_base_query().where(Complaint.ref_id == ref_id)).first()
    if not row:
        return None
    c, cat, dep = row
    out = to_dict(c, cat, dep)
    out["similar"] = similar_to_existing(db, ref_id)
    return out


def track_status(db: Session, ref_id: str) -> dict | None:
    row = db.execute(_base_query().where(Complaint.ref_id == ref_id)).first()
    if not row:
        return None
    c, category, _ = row
    return {
        "tracking_id": c.ref_id,
        "status": c.status,
        "submitted_on": c.complaint_date.isoformat(),
        "state": c.state,
        "district": c.district,
        "area": c.ward,
        "category": category,
        "resolution_date": c.resolution_date.isoformat() if c.resolution_date else None,
        "resolution_action": c.resolution_action or None,
    }


def similar_to_existing(db: Session, ref_id: str, k: int = 8, threshold: float | None = None) -> list[dict]:
    idx = an.ensure_ready(db)
    if ref_id not in idx.ids:
        return []
    vec = idx.matrix[idx.ids.index(ref_id)]
    return _hydrate(db, idx.query(vec, k, threshold or get_settings().similarity_threshold, exclude_id=ref_id))


def similar_to_text(db: Session, text: str, k: int, threshold: float) -> dict:
    idx = an.ensure_ready(db)
    vec = an.embedder().encode([clean_text(text)])[0]
    return {"results": _hydrate(db, idx.query(vec, k, threshold)), "threshold": threshold, "disclaimer": DISCLAIMER}


def _hydrate(db: Session, hits: list[dict]) -> list[dict]:
    if not hits:
        return []
    rows = db.execute(_base_query().where(Complaint.ref_id.in_([h["id"] for h in hits]))).all()
    by = {c.ref_id: to_dict(c, cat, dep) for c, cat, dep in rows}
    return [{**by[h["id"]], "similarity": h["score"], "is_near_duplicate": h["is_near_duplicate"]}
            for h in hits if h["id"] in by]


def create(db: Session, data: dict) -> dict:
    text = clean_text(data["description"])
    clf = an.get_classifier(db)
    pred = clf.predict([text])[0] if clf.trained else {"category": None, "confidence": None, "department": None}
    cat_code = data.get("category") or pred["category"]
    dept_name = data.get("department") or (CATEGORY_TO_DEPARTMENT.get(cat_code) if cat_code else None)
    cat = get_category(db, cat_code, dept_name) if cat_code else None
    dept = get_department(db, dept_name) if dept_name else None
    ward_n = db.scalar(select(func.count(Complaint.id)).where(
        Complaint.ward == data["ward"], Complaint.district == data["district"],
        Complaint.category_id == (cat.id if cat else None))) or 0
    c = Complaint(ref_id=f"CL-{uuid4().hex.upper()}", description=text, language=detect_language(text),
                  department_id=dept.id if dept else None, category_id=cat.id if cat else None,
                  state=data.get("state") or "", district=data["district"], ward=data["ward"],
                  complaint_date=data["complaint_date"],
                  status="Open", predicted_category=pred["category"], predicted_confidence=pred["confidence"],
                  urgency=predict_urgency(text, ward_n)["level"],
                  is_synthetic=data.get("is_synthetic", False))
    db.add(c)
    db.commit()
    similar = []
    idx = an.ensure_ready(db)
    vec = an.embedder().encode([text])[0]
    similar = _hydrate(db, idx.query(vec, 5, get_settings().similarity_threshold))
    # incremental index update
    idx.ids.append(c.ref_id)
    idx.matrix = np.vstack([idx.matrix, vec]) if idx.matrix.size else vec.reshape(1, -1)
    if an.embedder().persistent:
        c.embedding = vec.astype(np.float32).tobytes()
        db.commit()
    return {"complaint": to_dict(c, cat.code if cat else None, dept.name if dept else None),
            "prediction": pred, "urgency": predict_urgency(text, ward_n), "similar": similar,
            "disclaimer": DISCLAIMER}


def correct_category(db: Session, ref_id: str, category: str) -> dict | None:
    c = db.scalar(select(Complaint).where(Complaint.ref_id == ref_id))
    if not c:
        return None
    dept_name = CATEGORY_TO_DEPARTMENT.get(category)
    cat = get_category(db, category, dept_name)
    c.category_id, c.category_corrected = cat.id, True
    if dept_name:
        c.department_id = get_department(db, dept_name).id
    db.commit()
    an.STATE.classifier = None  # retrain with corrected label next time
    return get_detail(db, ref_id)


def import_frame(db: Session, df: pd.DataFrame, replace: bool = False) -> dict:
    """Insert validated rows. Categories/departments missing in the file are predicted."""
    from app.models import Cluster, ClusterEvidence, Intervention, Recommendation, RootCauseReport, RootCauseReview
    if replace:
        for m in (Intervention, Recommendation, RootCauseReview, RootCauseReport, ClusterEvidence):
            db.query(m).delete()
        db.query(Complaint).update({Complaint.cluster_id: None})
        db.query(Cluster).delete()
        db.query(Complaint).delete()
        db.commit()
    existing = set(db.scalars(select(Complaint.ref_id)).all())
    clf = an.get_classifier(db) if (df["category"] == "").any() else None
    miss = df["category"] == ""
    if clf is not None and clf.trained and miss.any():
        preds = clf.predict(df.loc[miss, "description"].tolist())
        df.loc[miss, "category"] = [p["category"] for p in preds]
    nxt = (db.scalar(select(func.max(Complaint.id))) or 0) + 1
    added = skipped = 0
    for i, r in df.iterrows():
        ref = r["ref_id"] or f"UP-{nxt + i:06d}"
        if ref in existing:
            skipped += 1
            continue
        cat_code = r["category"] or None
        dept_name = r["department"] or (CATEGORY_TO_DEPARTMENT.get(cat_code) if cat_code else None)
        cat = get_category(db, cat_code, dept_name) if cat_code else None
        dept = get_department(db, dept_name) if dept_name else None
        db.add(Complaint(ref_id=ref, description=r["description"], language=r["language"],
                         department_id=dept.id if dept else None, category_id=cat.id if cat else None,
                         state=r["state"], district=r["district"], ward=r["ward"],
                         complaint_date=r["complaint_date"].date(),
                         status=r["status"], resolution_date=r["resolution_date"].date() if pd.notna(r["resolution_date"]) else None,
                         resolution_action=r["resolution_action"], reopen_count=int(r["reopen_count"]),
                         predicted_category=cat_code, is_synthetic=bool(r["is_synthetic"])))
        existing.add(ref)
        added += 1
    db.commit()
    an.STATE.index = None
    an.STATE.classifier = None
    return {"added": added, "skipped_duplicates": skipped}
