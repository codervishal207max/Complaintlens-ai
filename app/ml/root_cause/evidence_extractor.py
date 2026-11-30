"""Extract verifiable evidence for a cluster from the data (no inference beyond the data)."""
import pandas as pd

from app.ml.preprocessing.language_processor import extract_concepts


def concept_shares(descriptions: list[str]) -> dict[str, float]:
    n = max(len(descriptions), 1)
    counts: dict[str, int] = {}
    for t in descriptions:
        for c in extract_concepts(t):
            counts[c] = counts.get(c, 0) + 1
    return {c: round(v / n, 4) for c, v in sorted(counts.items(), key=lambda kv: -kv[1])}


def pick_examples(d: pd.DataFrame, k: int = 5) -> list[dict]:
    d = d.sort_values("complaint_date")
    picked = []
    for _, g in d.groupby("language"):
        picked += [g.iloc[0], g.iloc[-1]]
    picked = {r["id"]: r for r in picked}
    rows = list(picked.values())[:k]
    return [{"id": r["id"], "date": r["complaint_date"].date().isoformat(), "language": r["language"],
             "status": r["status"], "text": r["description"]} for r in rows]


def build_evidence(d: pd.DataFrame, metrics: dict, quality: dict, geo_share: float) -> dict:
    shares = concept_shares(d["description"].tolist())
    actions = d["resolution_action"].fillna("")
    action_counts = actions[actions != ""].value_counts().head(5).to_dict()
    return {"concept_shares": shares, "resolution_actions": {k: int(v) for k, v in action_counts.items()},
            "language_mix": {k: int(v) for k, v in d["language"].value_counts().items()},
            "geographic_concentration": geo_share, "metrics": metrics,
            "triggered_signals": [s["signal"] for s in quality["signals"] if s["triggered"]],
            "examples": pick_examples(d)}
