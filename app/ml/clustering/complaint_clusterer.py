"""Recurring-issue clustering.

Complaints are first grouped by (state, district, ward, category) - geography and service are hard
constraints - then DBSCAN over semantic embeddings separates dense recurring groups from
semantic outliers inside each group. Noise points are excluded from clusters.
"""
import hashlib

import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN


def cluster_id(state: str, district: str, ward: str, category: str, label: int = 0) -> str:
    raw = f"{state}|{district}|{ward}|{category}|{label}"
    return "CL-" + hashlib.md5(raw.encode()).hexdigest()[:8].upper()


def find_clusters(df: pd.DataFrame, X: np.ndarray, min_cluster_size: int = 5,
                  eps: float = 0.7) -> list[dict]:
    """df must be positionally aligned with X. Returns [{cluster_id, state, district, ward, category, positions}]."""
    clusters = []
    for (state, district, ward, category), grp in df.groupby(["state", "district", "ward", "category"], sort=True):
        pos = grp.index.to_numpy()
        if len(pos) < min_cluster_size:
            continue
        labels = DBSCAN(eps=eps, min_samples=min(3, min_cluster_size), metric="cosine").fit_predict(X[pos])
        for lab in sorted(set(labels) - {-1}):
            members = pos[labels == lab]
            if len(members) >= min_cluster_size:
                clusters.append({"cluster_id": cluster_id(state, district, ward, category, int(lab)),
                                 "state": state, "district": district, "ward": ward, "category": category,
                                 "positions": members.tolist()})
    return clusters
