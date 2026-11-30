"""Text cleaning + PII redaction hook for complaint text."""
import re
import unicodedata

from app.utils.pii_redactor import redact_pii


def clean_text(text: str) -> str:
    """Normalize unicode, redact PII, collapse whitespace. Keeps Devanagari intact."""
    if not isinstance(text, str):
        return ""
    t = unicodedata.normalize("NFC", text)
    t = redact_pii(t)
    t = re.sub(r"[\u200b\u200c\u200d]", "", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t
