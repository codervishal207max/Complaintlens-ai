"""Validate and sanitize uploaded complaint CSVs. Row-level problems are reported, not fatal."""
import io

import pandas as pd

from app.ml.preprocessing.language_processor import detect_language
from app.ml.preprocessing.text_cleaner import clean_text

REQUIRED = ["description", "district", "ward", "complaint_date"]
OPTIONAL = ["complaint_id", "state", "language", "department", "category", "status", "resolution_date",
            "resolution_action", "reopen_count", "is_synthetic"]
VALID_STATUS = {"open": "Open", "resolved": "Resolved", "reopened": "Reopened", "closed": "Resolved"}


class CSVValidationError(ValueError):
    pass


def _safe(v) -> str:
    """Neutralize spreadsheet-formula injection and trim."""
    s = "" if pd.isna(v) else str(v).strip()
    return s.lstrip("=+@\t\r") if s[:1] in "=+@\t\r" else s


def parse_csv(content: bytes, max_rows: int) -> tuple[pd.DataFrame, list[str]]:
    try:
        raw = pd.read_csv(io.BytesIO(content), dtype=str, encoding="utf-8-sig", keep_default_na=False)
    except Exception as exc:
        raise CSVValidationError(f"Could not parse CSV: {exc}") from exc
    raw.columns = [c.strip().lower() for c in raw.columns]
    missing = [c for c in REQUIRED if c not in raw.columns]
    if missing:
        raise CSVValidationError(f"Missing required column(s): {', '.join(missing)}")
    if len(raw) == 0:
        raise CSVValidationError("CSV has no data rows.")
    if len(raw) > max_rows:
        raise CSVValidationError(f"Too many rows ({len(raw)}); limit is {max_rows}.")
    for c in OPTIONAL:
        if c not in raw.columns:
            raw[c] = ""
    errors, keep = [], []
    out = pd.DataFrame(index=raw.index)
    out["description"] = raw["description"].map(lambda v: clean_text(_safe(v)))
    out["state"] = raw["state"].map(_safe).str.slice(0, 60)
    out["district"] = raw["district"].map(_safe).str.slice(0, 60)
    out["ward"] = raw["ward"].map(_safe).str.slice(0, 60)
    out["complaint_date"] = pd.to_datetime(raw["complaint_date"], errors="coerce")
    out["resolution_date"] = pd.to_datetime(raw["resolution_date"].replace("", None), errors="coerce")
    out["status"] = raw["status"].map(lambda v: VALID_STATUS.get(_safe(v).lower(), "Open"))
    out["reopen_count"] = pd.to_numeric(raw["reopen_count"], errors="coerce").fillna(0).clip(lower=0).astype(int)
    out["language"] = [(_safe(l) or detect_language(d)) for l, d in zip(raw["language"], out["description"])]
    out["category"] = raw["category"].map(_safe).str.lower().str.replace(" ", "_")
    out["department"] = raw["department"].map(_safe)
    out["resolution_action"] = raw["resolution_action"].map(lambda v: clean_text(_safe(v))).str.slice(0, 200)
    out["ref_id"] = raw["complaint_id"].map(_safe).str.slice(0, 40)
    out["is_synthetic"] = raw["is_synthetic"].str.lower().isin(["true", "1", "yes"])
    for i, r in out.iterrows():
        problems = []
        if len(r["description"]) < 5 or len(r["description"]) > 2000:
            problems.append("description must be 5-2000 characters")
        if pd.isna(r["complaint_date"]):
            problems.append("invalid complaint_date")
        if not r["district"] or not r["ward"]:
            problems.append("district and ward are required")
        if problems:
            errors.append(f"row {i + 2}: {'; '.join(problems)}")
        else:
            keep.append(i)
    return out.loc[keep].reset_index(drop=True), errors
