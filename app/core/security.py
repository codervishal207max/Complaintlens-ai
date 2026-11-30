"""Upload hardening helpers. (Authentication is a P2 item and intentionally not included in this MVP.)"""
from fastapi import HTTPException

ALLOWED_CONTENT = {"text/csv", "application/vnd.ms-excel", "application/csv", "text/plain",
                   "application/octet-stream"}


def validate_upload(filename: str | None, content_type: str | None, size: int, max_mb: int) -> None:
    if not filename or not filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only .csv files are accepted.")
    if content_type and content_type not in ALLOWED_CONTENT:
        raise HTTPException(status_code=415, detail=f"Unsupported content type: {content_type}")
    if size > max_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"File exceeds {max_mb} MB limit.")
    if size == 0:
        raise HTTPException(status_code=400, detail="Empty file.")
