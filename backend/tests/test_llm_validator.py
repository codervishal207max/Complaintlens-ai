import json

import pytest

from app.llm.output_validator import validate_narrative
from app.ml.root_cause.root_cause_engine import INSUFFICIENT

FACTS = ["48 related complaints between 2026-03-01 and 2026-06-01", "Repeat rate 90%"]


def _raw(**over):
    d = {"summary": "48 complaints recur with a repeat rate of 90%.", "hypothesis": "Possible leakage (hypothesis).",
         "evidence_used": ["48 related complaints"], "confidence_rationale": "Based on 90% repeat rate.",
         "caveats": ["Verify with records."]}
    d.update(over)
    return json.dumps(d)


def test_valid_output_passes():
    assert validate_narrative(_raw(), FACTS, False).summary


def test_invented_numbers_rejected():
    with pytest.raises(ValueError):
        validate_narrative(_raw(summary="There were 75 complaints and repeat rate 90%."), FACTS, False)


def test_malformed_json_rejected():
    with pytest.raises(ValueError):
        validate_narrative("not json", FACTS, False)


def test_insufficient_statement_must_be_preserved():
    with pytest.raises(ValueError):
        validate_narrative(_raw(), FACTS, True)
    ok = _raw(summary=f"{INSUFFICIENT} 48 complaints noted.")
    assert validate_narrative(ok, FACTS, True)
