"""Seed DB with SYNTHETIC demo data, run analytics, and add one illustrative demo intervention.
Usage (from backend/):  python -m scripts.seed
"""
from datetime import timedelta

import pandas as pd
from sqlalchemy import select

from app.core.config import get_settings
from app.core.database import SessionLocal, init_db
from app.models import Cluster, Intervention
from app.services import analytics_service as an
from app.services import complaint_service as svc
from app.utils.csv_parser import parse_csv


def main():
    init_db()
    with open(get_settings().demo_dataset_path, "rb") as f:
        df, errors = parse_csv(f.read(), 100000)
    with SessionLocal() as db:
        print("import:", svc.import_frame(db, df, replace=True), "rejected:", len(errors))
        print("analysis:", an.process(db))
        c = db.scalars(select(Cluster).order_by(Cluster.size.desc())).first()
        if c:
            last = pd.Timestamp(c.metrics["last_complaint"])
            db.add(Intervention(cluster_id=c.id, intervention_type="Field inspection (DEMO)",
                                description="Illustrative demo record - synthetic scenario, not a real action.",
                                department=c.department, action_date=(last - timedelta(days=70)).date(),
                                status="Completed", verification_notes="Demo data only."))
            db.commit()
            print("demo intervention added for", c.id, c.title)


if __name__ == "__main__":
    main()
