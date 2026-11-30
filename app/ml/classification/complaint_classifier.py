"""Category classifier (TF-IDF + Logistic Regression), department mapping, urgency rules."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_fscore_support
from sklearn.pipeline import Pipeline

from app.ml.preprocessing.language_processor import normalize_for_embedding

CATEGORY_TO_DEPARTMENT = {
    "water_supply": "Public Health Engineering",
    "streetlight": "Municipal Electrical Wing",
    "road_damage": "Public Works Department",
    "garbage_collection": "Municipal Sanitation",
    "drainage": "Urban Drainage Wing",
    "electricity": "Electricity Distribution",
    "document_delay": "Revenue & Certificates",
}


class ComplaintClassifier:
    def __init__(self):
        self.pipe = Pipeline([
            ("tfidf", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), sublinear_tf=True, max_features=6000)),
            ("clf", LogisticRegression(max_iter=1000, C=5.0)),
        ])
        self.trained = False

    def train(self, texts: list[str], labels: list[str]) -> "ComplaintClassifier":
        self.pipe.fit([normalize_for_embedding(t) for t in texts], labels)
        self.trained = True
        return self

    def predict(self, texts: list[str]) -> list[dict]:
        X = [normalize_for_embedding(t) for t in texts]
        proba = self.pipe.predict_proba(X)
        classes = self.pipe.classes_
        out = []
        for row in proba:
            i = int(np.argmax(row))
            cat = str(classes[i])
            out.append({"category": cat, "confidence": round(float(row[i]), 4),
                        "department": CATEGORY_TO_DEPARTMENT.get(cat, "Unassigned")})
        return out

    def evaluate(self, texts: list[str], labels: list[str]) -> dict:
        pred = [p["category"] for p in self.predict(texts)]
        p, r, f, _ = precision_recall_fscore_support(labels, pred, average="macro", zero_division=0)
        acc = float(np.mean([a == b for a, b in zip(pred, labels)]))
        return {"precision_macro": round(float(p), 4), "recall_macro": round(float(r), 4),
                "f1_macro": round(float(f), 4), "accuracy": round(acc, 4), "n": len(labels)}


_HIGH = ["accident", "danger", "खतरनाक", "sewage", "overflow", "hospital", "child", "school", "fire", "electric shock",
         "darr", "अंधेरा", "andhera", "dark at night"]
_MED = ["days", "week", "again", "repeated", "baar baar", "बार", "दिन", "no water", "nahi aa", "नहीं"]


def predict_urgency(text: str, ward_complaint_count: int = 0) -> dict:
    t = (text or "").lower()
    reasons = [f"safety/health cue: '{k}'" for k in _HIGH if k in t]
    level = "High" if reasons else "Low"
    if level == "Low":
        med = [f"persistence cue: '{k}'" for k in _MED if k in t]
        if med or ward_complaint_count >= 5:
            level, reasons = "Medium", med or []
    if ward_complaint_count >= 5:
        reasons.append(f"{ward_complaint_count} similar recent complaints in same ward")
    return {"level": level, "reasons": reasons, "note": "Rule-based indicator; officer review required."}
