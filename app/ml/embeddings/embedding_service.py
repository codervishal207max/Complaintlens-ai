"""Embedding generation: Sentence-Transformers (multilingual) with TF-IDF fallback."""
import logging

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from app.ml.preprocessing.language_processor import normalize_for_embedding

log = logging.getLogger(__name__)
ST_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"


class EmbeddingService:
    """backend: 'auto' | 'sentence-transformers' | 'tfidf'."""

    def __init__(self, backend: str = "auto", model_name: str = ST_MODEL):
        self.model_name = model_name
        self._st = None
        self._tfidf: TfidfVectorizer | None = None
        self.backend = "tfidf"
        if backend in ("auto", "sentence-transformers"):
            try:
                from sentence_transformers import SentenceTransformer  # heavy import
                self._st = SentenceTransformer(model_name)
                self.backend = "sentence-transformers"
            except Exception as exc:  # missing package / offline model download
                log.warning("Sentence-Transformers unavailable (%s); using TF-IDF fallback", exc)
                if backend == "sentence-transformers":
                    raise

    @property
    def persistent(self) -> bool:
        """True if embeddings stay valid across restarts (fixed pretrained model)."""
        return self.backend == "sentence-transformers"

    def fit(self, texts: list[str]) -> "EmbeddingService":
        if self.backend == "tfidf":
            self._tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), max_features=3000,
                                          sublinear_tf=True)
            self._tfidf.fit([normalize_for_embedding(t) for t in texts])
        return self

    def encode(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, 1), dtype=np.float32)
        if self.backend == "sentence-transformers":
            v = self._st.encode(texts, normalize_embeddings=True, show_progress_bar=False)
            return np.asarray(v, dtype=np.float32)
        if self._tfidf is None:
            self.fit(texts)
        m = self._tfidf.transform([normalize_for_embedding(t) for t in texts]).toarray().astype(np.float32)
        n = np.linalg.norm(m, axis=1, keepdims=True)
        return m / np.where(n == 0, 1, n)
