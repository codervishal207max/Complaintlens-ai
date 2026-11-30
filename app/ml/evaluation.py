"""Evaluation utilities. Metrics are computed on SYNTHETIC labels only; see docs for caveats."""
import numpy as np
import pandas as pd

from app.ml.classification.complaint_classifier import ComplaintClassifier
from app.ml.embeddings.embedding_service import EmbeddingService
from app.ml.embeddings.similarity_search import SimilarityIndex


def evaluate_classifier(train: pd.DataFrame, test: pd.DataFrame) -> dict:
    clf = ComplaintClassifier().train(train["description"].tolist(), train["category"].tolist())
    m = clf.evaluate(test["description"].tolist(), test["category"].tolist())
    m["note"] = ("Measured on synthetic, template-generated text. Scores are optimistic and are NOT "
                 "indicative of real-world accuracy.")
    return m


def evaluate_similarity(test: pd.DataFrame, emb: EmbeddingService, k: int = 5, sample: int = 200,
                        threshold: float = 0.4, seed: int = 0) -> dict:
    texts = test["description"].tolist()
    emb.fit(texts)
    X = emb.encode(texts)
    idx = SimilarityIndex(test["id"].tolist(), X)
    cats = dict(zip(test["id"], test["category"]))
    langs = dict(zip(test["id"], test["language"]))
    rng = np.random.default_rng(seed)
    picks = rng.choice(len(test), size=min(sample, len(test)), replace=False)
    prec, cross_prec, n_eval, n_cross = 0.0, 0.0, 0, 0
    for i in picks:
        qid = test["id"].iloc[i]
        hits = idx.query(X[i], k=k, threshold=threshold, exclude_id=qid)
        if not hits:
            continue
        n_eval += 1
        prec += np.mean([cats[h["id"]] == cats[qid] for h in hits])
        cross = [h for h in hits if langs[h["id"]] != langs[qid]]
        if cross:
            n_cross += 1
            cross_prec += np.mean([cats[h["id"]] == cats[qid] for h in cross])
    return {"backend": emb.backend, "k": k, "threshold": threshold, "queries_with_results": n_eval,
            "precision_at_k_same_category": round(float(prec / n_eval), 4) if n_eval else None,
            "cross_language_precision": round(float(cross_prec / n_cross), 4) if n_cross else None,
            "note": "Same-category agreement on synthetic data used as a proxy for relatedness; "
                    "human review is required for real complaints."}
