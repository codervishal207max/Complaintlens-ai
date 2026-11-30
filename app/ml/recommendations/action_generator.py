"""Preventive action recommendations grounded in the hypothesis. Nothing is claimed as already done."""

ACTIONS = {
    "pipeline_leak": ("Inspect the affected pipeline section for leaks, review earlier repair records for this ward, "
                      "and replace (not patch) the damaged segment if confirmed.",
                      "Fewer repeat supply complaints from this ward", "Field inspection report; pressure readings; repair history"),
    "low_pressure": ("Check pressure at source and tail-end points, inspect valves/pump schedule, and record readings.",
                     "Stable pressure; fewer low-pressure complaints", "Logged pressure readings before and after"),
    "supply_schedule": ("Verify the published supply schedule against actual valve/pump operation and publish a fixed timetable.",
                        "Predictable supply; fewer 'no water' complaints", "Operation logs vs. schedule"),
    "fixture_failure": ("Audit feeder, fuse and fixture condition on this stretch; replace failing units in one planned drive.",
                        "Fewer repeat outage complaints", "Audit sheet; post-repair night inspection"),
    "poor_patching": ("Inspect base layer of the damaged stretch; plan a proper relay instead of repeated patching.",
                      "Potholes stop reappearing", "Inspection photos; material/work order record"),
    "route_gap": ("Review the collection route, frequency and vehicle capacity for this ward; adjust schedule.",
                  "Fewer missed-collection complaints", "Route logs; GPS or supervisor confirmation"),
    "chronic_blockage": ("Desilt and inspect the drain line end-to-end, check line capacity, schedule periodic cleaning.",
                         "No overflow recurrence after cleaning", "Desilting record; capacity check"),
    "transformer_overload": ("Check transformer load vs. rated capacity and voltage at consumer end; plan load balancing or upgrade.",
                             "Fewer outage/voltage complaints", "Load survey; tripping log"),
    "process_backlog": ("Review pending application queue, find the bottleneck stage and clear aged cases first.",
                        "Lower pending count and processing time", "Queue ageing report"),
}


def recommend(category: str, hypothesis: dict, quality: dict, n: int, title: str) -> dict:
    key = hypothesis["key"]
    high = quality["level"] == "High risk" or n >= 40
    priority = "High" if high else "Medium" if quality["level"] == "Moderate risk" or n >= 15 else "Low"
    monitoring = 60 if priority in ("High", "Medium") else 30
    if key == "insufficient":
        return {"issue": title, "evidence": hypothesis["evidence_points"], "probable_cause": hypothesis["probable_root_cause"],
                "recommended_action": "Collect more evidence: field visit, review of maintenance records, and "
                                      "structured complaint follow-up before choosing an intervention.",
                "priority": priority, "expected_outcome": "Clearer basis for choosing an intervention",
                "monitoring_period_days": monitoring,
                "verification_requirements": "Operational records from the department; officer review"}
    act, outcome, verify = ACTIONS[key]
    return {"issue": title, "evidence": hypothesis["evidence_points"], "probable_cause": hypothesis["probable_root_cause"],
            "recommended_action": act, "priority": priority, "expected_outcome": outcome + " (expectation, not guaranteed)",
            "monitoring_period_days": monitoring, "verification_requirements": verify,
            "status_note": "Recommended only - no action is assumed to have been performed."}
