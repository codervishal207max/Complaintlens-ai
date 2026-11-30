"""Lightweight regex PII redaction (phones, emails, Aadhaar-like numbers, house numbers)."""
import re

_PATTERNS = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "[EMAIL]"),
    (re.compile(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b"), "[ID]"),
    (re.compile(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)"), "[PHONE]"),
    (re.compile(r"(?i)\b(?:house\s*(?:no\.?)?|h\.?\s?no\.?|flat\s*(?:no\.?)?)\s*[#:]?\s*[\w/-]*\d[\w/-]*"), "[ADDRESS]"),
]


def redact_pii(text: str) -> str:
    for pat, repl in _PATTERNS:
        text = pat.sub(repl, text)
    return text
