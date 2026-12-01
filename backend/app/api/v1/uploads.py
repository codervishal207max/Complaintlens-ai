from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.firebase_auth import require_admin_user
from app.core.security import validate_upload
from app.services import analytics_service as an
from app.services import complaint_service as svc
from app.utils.csv_parser import CSVValidationError, parse_csv

router = APIRouter(prefix="/uploads", tags=["uploads"])


@router.post("/csv")
async def upload_csv(file: UploadFile = File(...), replace: bool = Form(False), auto_process: bool = Form(True),
                     db: Session = Depends(get_db), _admin: dict = Depends(require_admin_user)):
    s = get_settings()
    content = await file.read(s.max_upload_mb * 1024 * 1024 + 1)
    validate_upload(file.filename, file.content_type, len(content), s.max_upload_mb)
    try:
        df, errors = parse_csv(content, s.max_upload_rows)
    except CSVValidationError as exc:
        raise HTTPException(422, str(exc))
    if df.empty:
        raise HTTPException(422, {"message": "No valid rows.", "errors": errors[:20]})
    result = svc.import_frame(db, df, replace=replace)
    out = {**result, "rows_rejected": len(errors), "errors": errors[:20]}
    if auto_process:
        out["processing"] = an.process(db)
    return out


@router.post("/process")
def process(db: Session = Depends(get_db), _admin: dict = Depends(require_admin_user)):
    return an.process(db)


@router.post("/load-demo")
def load_demo(db: Session = Depends(get_db), _admin: dict = Depends(require_admin_user)):
    """Load the bundled SYNTHETIC demo dataset (not official government data) and analyze it."""
    p = get_settings().demo_dataset_path
    try:
        with open(p, "rb") as f:
            df, errors = parse_csv(f.read(), 100000)
    except FileNotFoundError:
        raise HTTPException(404, "Demo dataset not found. Run dataset/scripts/generate_dataset.py")
    res = svc.import_frame(db, df, replace=True)
    return {**res, "processing": an.process(db), "label": "Synthetic demo data"}
