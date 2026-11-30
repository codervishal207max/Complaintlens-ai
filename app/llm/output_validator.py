"""Pydantic validation + simple hallucination guards for LLM output."""
import json
import re

from pydantic import BaseModel, Field, ValidationError

from app.ml.root_cause.root_cause_engine import INSUFFICIENT


class Narrative(BaseModel):
    summary: str = Field(min_length=10, max_length=1500)
    hypothesis: str = Field(min_length=5, max_length=800)
    evidence_used: list[str] = Field(max_length=15)
    confidence_rationale: str = Field(max_length=800)
    caveats: list[str] = Field(default_factory=list, max_length=10)


def _numbers(s: str) -> set[str]:
    return set(re.findall(r"\d+(?:\.\d+)?", s))


def validate_narrative(raw: str, facts: list[str], insufficient: bool) -> Narrative:
    """Raise ValueError if output is malformed or introduces numbers/claims not in the facts."""
    try:
        text = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M).strip()
        n = Narrative.model_validate(json.loads(text))
    except (json.JSONDecodeError, ValidationError) as exc:
        raise ValueError(f"invalid LLM JSON: {exc}") from exc
    allowed = _numbers(" ".join(facts))
    body = " ".join([n.summary, n.hypothesis, n.confidence_rationale, *n.evidence_used, *n.caveats])
    extra = _numbers(body) - allowed
    if extra:
        raise ValueError(f"LLM introduced numbers not present in evidence: {sorted(extra)}")
    if insufficient and INSUFFICIENT not in (n.summary + n.hypothesis):
        raise ValueError("LLM did not preserve the insufficient-evidence statement")
    return n
