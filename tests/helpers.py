from functools import lru_cache
from pathlib import Path

import pandas as pd

from app.ml.embeddings.embedding_service import EmbeddingService
from app.ml.preprocessing.text_cleaner import clean_text

ROOT = Path(__file__).resolve().parents[2]


@lru_cache
def demo():
    df = pd.read_csv(ROOT / "dataset/raw/synthetic_grievances.csv").rename(columns={"complaint_id": "id"})
    df["description"] = df["description"].map(clean_text)
    emb = EmbeddingService("tfidf").fit(df["description"].tolist())
    return df, emb, emb.encode(df["description"].tolist())
