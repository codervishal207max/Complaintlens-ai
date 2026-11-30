"""Orchestrates embeddings, similarity index, classifier training and the clustering pipeline."""
import logging
import threading

import numpy as np
import pandas as pd
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.ml.classification.complaint_classifier import ComplaintClassifier
from app.ml.embeddings.embedding_service import EmbeddingService
from app.ml.embeddings.similarity_search import SimilarityIndex
from app.ml.pipeline import run_analysis
from app.models import Complaint
from app.repositories import cluster_repository as crepo
from app.repositories.complaint_repository import complaints_frame, stored_embeddings

log = logging.getLogger(__name__)
_lock = threading.RLock()


class State:
    embedder: EmbeddingService | None = None
    index: SimilarityIndex | None = None
    classifier: ComplaintClassifier | None = None


STATE = State()


def embedder() -> EmbeddingService:
    if STATE.embedder is None:
        STATE.embedder = EmbeddingService(get_settings().embedding_backend)
    return STATE.embedder


def rebuild_index(db: Session) -> tuple[pd.DataFrame, np.ndarray]:
    with _lock:
        df = complaints_frame(db)
        emb = embedder()
        texts = df["description"].tolist()
        if df.empty:
            STATE.index = SimilarityIndex([], np.zeros((0, 1), dtype=np.float32))
            return df, np.zeros((0, 1), dtype=np.float32)
        emb.fit(texts)
        cached = stored_embeddings(db) if emb.persistent else {}
        missing = [i for i, rid in enumerate(df["id"]) if rid not in cached]
        X = np.zeros((len(df), 0), dtype=np.float32)
        if missing:
            enc = emb.encode([texts[i] for i in missing])
            X = np.zeros((len(df), enc.shape[1]), dtype=np.float32)
            for j, i in enumerate(missing):
                X[i] = enc[j]
        for i, rid in enumerate(df["id"]):
            if rid in cached:
                if X.shape[1] == 0:
                    X = np.zeros((len(df), len(cached[rid])), dtype=np.float32)
                X[i] = cached[rid]
        if emb.persistent and missing:
            for i in missing:
                db.execute(update(Complaint).where(Complaint.ref_id == df["id"].iloc[i]).values(embedding=X[i].tobytes()))
            db.commit()
        STATE.index = SimilarityIndex(df["id"].tolist(), X)
        return df, X


def ensure_ready(db: Session) -> SimilarityIndex:
    if STATE.index is None:
        rebuild_index(db)
    return STATE.index


def get_classifier(db: Session) -> ComplaintClassifier:
    if STATE.classifier is not None and STATE.classifier.trained:
        return STATE.classifier
    df = complaints_frame(db)
    df = df[df["category"] != "unassigned"]
    clf = ComplaintClassifier()
    if len(df) >= 50 and df["category"].nunique() >= 2:
        clf.train(df["description"].tolist(), df["category"].tolist())
    else:
        import os
        p = get_settings().demo_dataset_path
        if os.path.exists(p):
            d = pd.read_csv(p)
            clf.train(d["description"].tolist(), d["category"].tolist())
    STATE.classifier = clf
    return clf


def narrative_fallback(r: dict) -> dict:
    from app.services.root_cause_service import fallback_narrative
    return fallback_narrative(r["title"], r["hypothesis"], facts_from_result(r))


def facts_from_result(r: dict) -> list[str]:
    m, ev, q = r["metrics"], r["evidence"], r["quality"]
    pct = lambda x: int(round(x * 100))
    facts = [f"{m['total']} related complaints between {m['first_complaint']} and {m['last_complaint']}",
             f"Repeat rate {pct(m['repeat_rate'])}%, reopen rate {pct(m['reopen_rate'])}%, trend {m['trend']}; "
             f"last 30 days {m['last_30d']} complaints vs prior 30 days {m['prior_30d']}",
             f"{pct(ev['geographic_concentration'])}% of this service's complaints in the district come from {r['ward']}",
             f"Resolution-quality indicator {q['score']}/100 ({q['level']})"]
    for a, c in list(ev["resolution_actions"].items())[:3]:
        facts.append(f"Resolution action '{a}' recorded {c} times")
    for cpt, s in list(ev["concept_shares"].items())[:4]:
        facts.append(f"{pct(s)}% of complaints mention cue '{cpt}'")
    return facts


def process(db: Session) -> dict:
    s = get_settings()
    df, X = rebuild_index(db)
    if df.empty:
        return {"complaints": 0, "clusters": 0}
    results = run_analysis(df, X, min_cluster_size=s.min_cluster_size)
    crepo.replace_clusters(db, results, narrative_fallback)
    STATE.classifier = None  # retrain lazily on fresh data
    return {"complaints": len(df), "clusters": len(results), "embedding_backend": embedder().backend}
