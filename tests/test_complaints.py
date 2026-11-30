import io

import pytest

from app.ml.classification.complaint_classifier import ComplaintClassifier, predict_urgency
from app.ml.embeddings.similarity_search import SimilarityIndex
from app.ml.preprocessing.language_processor import detect_language, extract_concepts
from app.ml.preprocessing.text_cleaner import clean_text
from app.utils.csv_parser import CSVValidationError, parse_csv
from tests.helpers import demo


def test_dataset_loads_and_is_labeled_synthetic():
    df, _, _ = demo()
    assert 1000 <= len(df) <= 2000
    assert set(df["is_synthetic"].astype(str).str.lower()) == {"true"}
    assert df["id"].is_unique and df["id"].str.startswith("DEMO-").all()
    assert {"English", "Hindi", "Hinglish"} <= set(df["language"])


def test_pii_is_redacted():
    t = clean_text("Call me on 9876543210 or a.b@mail.com, Aadhaar 1234 5678 9012, house no 12/B")
    for bad in ("9876543210", "a.b@mail.com", "1234 5678 9012", "12/B"):
        assert bad not in t


def test_language_detection():
    assert detect_language("पानी नहीं आ रहा") == "Hindi"
    assert detect_language("Paani nahi aa raha hai") == "Hinglish"
    assert detect_language("No water supply") == "English"


def test_concepts_cross_language():
    assert "water" in extract_concepts("Paani nahi aa raha") & extract_concepts("पानी की सप्लाई बंद")
    assert "leak" in extract_concepts("पाइपलाइन लीक हो रही है")


def test_classifier_beats_chance_on_holdout():
    df, _, _ = demo()
    tr, te = df.iloc[::2], df.iloc[1::2]
    m = ComplaintClassifier().train(tr["description"].tolist(), tr["category"].tolist()).evaluate(
        te["description"].tolist(), te["category"].tolist())
    assert m["f1_macro"] > 0.9  # synthetic template data: optimistic, only a sanity check


def test_similarity_finds_related_across_languages():
    df, emb, X = demo()
    idx = SimilarityIndex(df["id"].tolist(), X)
    q = emb.encode(["Paani nahi aa raha"])[0]
    hits = idx.query(q, k=10, threshold=0.2)
    cats = df.set_index("id").loc[[h["id"] for h in hits], "category"]
    assert len(hits) > 0 and (cats == "water_supply").mean() >= 0.8
    assert hits == sorted(hits, key=lambda h: -h["score"])


def test_threshold_is_respected():
    df, emb, X = demo()
    idx = SimilarityIndex(df["id"].tolist(), X)
    assert all(h["score"] >= 0.8 for h in idx.query(X[0], k=50, threshold=0.8))


def test_urgency_rules_are_explained():
    u = predict_urgency("Open sewage overflow, dangerous for children")
    assert u["level"] == "High" and u["reasons"]


def test_csv_validation():
    ok = b"description,district,ward,complaint_date\nNo water in area,Bhopal,Ward 3,2026-05-01\nbad,X,,notadate\n"
    df, errors = parse_csv(ok, 100)
    assert len(df) == 1 and len(errors) == 1
    with pytest.raises(CSVValidationError):
        parse_csv(b"foo,bar\n1,2\n", 100)
    with pytest.raises(CSVValidationError):
        parse_csv(ok, 1)


def test_csv_formula_injection_neutralized():
    df, _ = parse_csv(b"description,district,ward,complaint_date\n=cmd|' /C calc'!A0 no water,Bhopal,Ward 3,2026-05-01\n", 10)
    assert not df["description"].iloc[0].startswith("=")


def test_csv_resolution_actions_are_pii_redacted():
    data = b"description,district,ward,complaint_date,resolution_action\nNo water in the area,Bhopal,Ward 3,2026-05-01,Called 9876543210 and sent mail to help@example.com\n"
    df, errors = parse_csv(data, 10)
    assert not errors
    action = df["resolution_action"].iloc[0]
    assert "9876543210" not in action and "help@example.com" not in action
    assert "[PHONE]" in action and "[EMAIL]" in action
