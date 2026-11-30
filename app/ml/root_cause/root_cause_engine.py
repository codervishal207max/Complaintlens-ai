"""Evidence-based root-cause HYPOTHESES. Never asserts a confirmed cause.

Each rule looks for supporting concepts in complaint text. A hypothesis is only produced when
enough complaints support it; otherwise the report states insufficient evidence.
"""
INSUFFICIENT = "Insufficient evidence to determine the root cause."
MIN_COMPLAINTS = 5
MIN_SUPPORT = 0.30

RULES = {  # category -> [(key, concepts, hypothesis)]
    "water_supply": [
        ("pipeline_leak", ["leak"], "Recurring pipeline leakage or pipe damage in this ward's distribution line"),
        ("low_pressure", ["pressure"], "Pressure-control or valve-operation problem reducing delivery to this ward"),
        ("supply_schedule", ["no_supply", "irregular_timing"], "Irregular distribution scheduling or valve/pump operation gap"),
    ],
    "streetlight": [("fixture_failure", ["bulb_fuse", "repair_failed"],
                     "Recurring fixture, fuse or feeder faults not fixed at source")],
    "road_damage": [("poor_patching", ["repair_failed", "pothole"],
                     "Temporary patching without base repair, causing potholes to reappear")],
    "garbage_collection": [("route_gap", ["missed_collection"],
                            "Collection route/schedule gap or vehicle capacity shortfall for this ward")],
    "drainage": [("chronic_blockage", ["blocked", "repair_failed"],
                  "Chronic drain blockage (inadequate desilting or undersized line) recurring after cleaning")],
    "electricity": [("transformer_overload", ["transformer", "voltage", "power_cut"],
                     "Overloaded or unreliable local transformer / feeder causing outages and voltage swings")],
    "document_delay": [("process_backlog", ["pending"], "Processing backlog or verification bottleneck")],
}


def _support(shares: dict, concepts: list[str]) -> float:
    return max((shares.get(c, 0.0) for c in concepts), default=0.0)


def confidence_level(n: int, support: float, quality_score: int) -> tuple[str, float]:
    s = min(n / 30, 1) * 0.4 + min(support, 1) * 0.4 + (0.2 if quality_score >= 30 else 0.0)
    return ("High" if s >= 0.7 else "Medium" if s >= 0.45 else "Low"), round(s, 2)


def generate_hypothesis(category: str, n: int, evidence: dict, quality: dict) -> dict:
    shares = evidence["concept_shares"]
    best = None
    for key, concepts, text in RULES.get(category, []):
        sup = _support(shares, concepts)
        if best is None or sup > best[2]:
            best = (key, text, sup, concepts)
    sig = quality["signals"]
    notes = []
    if any(s["signal"] == "temporary_fix_share" and s["triggered"] for s in sig):
        notes.append("A large share of recorded resolutions are temporary-type actions, which may not remove "
                     "the underlying problem (hypothesis).")
    if best is None or n < MIN_COMPLAINTS or best[2] < MIN_SUPPORT:
        return {"key": "insufficient", "probable_root_cause": INSUFFICIENT, "confidence": "Insufficient",
                "confidence_score": 0.0, "evidence_points": [
                    f"{n} related complaints; strongest cue appears in {round((best[2] if best else 0) * 100)}% "
                    f"of them (needs >= {int(MIN_SUPPORT * 100)}%)."] + notes, "supporting_concepts": []}
    level, score = confidence_level(n, best[2], quality["score"])
    pts = [f"{round(best[2] * 100)}% of {n} complaints mention cues consistent with this hypothesis "
           f"({', '.join(best[3])}).",
           f"Repeat rate {round(evidence['metrics']['repeat_rate'] * 100)}%, reopen rate "
           f"{round(evidence['metrics']['reopen_rate'] * 100)}%, trend {evidence['metrics']['trend']}."] + notes
    return {"key": best[0], "probable_root_cause": best[1] + " - HYPOTHESIS, to be verified against operational records.",
            "confidence": level, "confidence_score": score, "evidence_points": pts, "supporting_concepts": best[3]}
