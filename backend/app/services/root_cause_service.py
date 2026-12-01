"""Root-cause narratives: LLM explanation of structured evidence with validated JSON + deterministic fallback."""
import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.llm.output_validator import validate_narrative
from app.llm.prompts import SYSTEM, build_prompt
from app.llm.provider import LLMError, get_provider
from app.ml.root_cause.root_cause_engine import INSUFFICIENT
from app.models import AnalysisLog, Cluster, ClusterEvidence, RootCauseReport

log = logging.getLogger(__name__)


def fallback_narrative(title: str, hyp: dict, facts: list[str]) -> dict:
    insufficient = hyp["key"] == "insufficient"
    return {"summary": (INSUFFICIENT if insufficient else f"{title}: complaints recur in this ward and service. "
                        "The probable cause below is a hypothesis derived from complaint text and resolution history."),
            "hypothesis": hyp["probable_root_cause"], "evidence_used": facts[:8],
            "confidence_rationale": f"Rule-based confidence: {hyp['confidence']} (score {hyp['confidence_score']}).",
            "caveats": ["Hypothesis only - verify against operational and maintenance records.",
                        "Semantic similarity of complaints does not prove a common root cause."]}


def analyze(db: Session, cluster_id: str) -> dict:
    from app.services.analytics_service import facts_from_result
    c = db.get(Cluster, cluster_id)
    if not c:
        raise LookupError("cluster not found")
    ev = db.scalar(select(ClusterEvidence).where(ClusterEvidence.cluster_id == cluster_id)).evidence
    rc = db.scalar(select(RootCauseReport).where(RootCauseReport.cluster_id == cluster_id))
    r = {"title": c.title, "ward": c.ward, "metrics": c.metrics, "quality": c.quality, "evidence": ev}
    facts = facts_from_result(r)
    insufficient = rc.hypothesis["key"] == "insufficient"
    provider = get_provider(get_settings())
    narrative, source = fallback_narrative(c.title, rc.hypothesis, facts), "rules"
    if provider:
        try:
            raw = provider.generate_json(SYSTEM, build_prompt(c.title, facts, rc.hypothesis["probable_root_cause"],
                                                             rc.hypothesis["confidence"]))
            narrative, source = validate_narrative(raw, facts, insufficient).model_dump(), "llm"
        except (LLMError, ValueError) as exc:
            log.warning("LLM narrative rejected for %s: %s", cluster_id, exc)
            db.add(AnalysisLog(event="llm_fallback", detail={"cluster": cluster_id, "reason": str(exc)[:300]}))
    rc.narrative, rc.source = narrative, source
    db.add(AnalysisLog(event="root_cause_narrative", detail={"cluster": cluster_id, "source": source}))
    db.commit()
    return {"source": source, "narrative": narrative}
