"""Cosine-similarity retrieval over L2-normalized embeddings."""
import numpy as np

DEFAULT_THRESHOLD = 0.55
DUPLICATE_THRESHOLD = 0.92
DISCLAIMER = ("Semantic similarity shows that complaints read alike; it does not by itself prove "
              "they share the same root cause.")


class SimilarityIndex:
    def __init__(self, ids: list, matrix: np.ndarray):
        self.ids = list(ids)
        self.matrix = matrix

    def query(self, vec: np.ndarray, k: int = 10, threshold: float = DEFAULT_THRESHOLD,
              exclude_id=None) -> list[dict]:
        if len(self.ids) == 0:
            return []
        scores = self.matrix @ vec.reshape(-1)
        order = np.argsort(-scores)
        out = []
        for i in order:
            if self.ids[i] == exclude_id:
                continue
            s = float(scores[i])
            if s < threshold or len(out) >= k:
                break
            out.append({"id": self.ids[i], "score": round(s, 4), "is_near_duplicate": s >= DUPLICATE_THRESHOLD})
        return out
