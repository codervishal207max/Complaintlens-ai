# ML / Analytics Pipeline

1. **Clean** - unicode normalize, regex PII redaction (phone, email, Aadhaar-like, house no.).
2. **Language processing** - detect Hindi/Hinglish/English; map multilingual cue words to canonical *concepts* (e.g. `paani`/`पानी` -> water; `लीक` -> leak).
3. **Embeddings** - `paraphrase-multilingual-MiniLM-L12-v2` (Sentence-Transformers) when installed; otherwise automatic TF-IDF char n-gram fallback (+ concept tokens). The fallback cannot truly match unrelated Hindi/English wording; it relies on the concept layer.
4. **Similar complaints** - cosine similarity, configurable threshold (default 0.55), near-duplicate flag at 0.92.
5. **Classification** - TF-IDF + Logistic Regression for category; department via mapping; rule-based urgency with stated reasons.
6. **Clustering** - hard grouping by (district, ward, category), then DBSCAN (cosine, eps 0.7) removes semantic outliers; min cluster size 5.
7. **Recurrence** - a complaint is a *repeat* if reopened or filed within 30 days after an earlier complaint in the group was resolved.
8. **Resolution-quality** - additive rules (reopen >=15%: 25, repeat >=50%: 25, temporary fixes >=50%: 20, rising trend: 15, >=3 long-unresolved: 15). >=60 High, >=30 Moderate. Location+service level only; never individual officers.
9. **Root-cause hypotheses** - rules over concept support in complaint text. Needs >=5 complaints and >=30% support, else: *"Insufficient evidence to determine the root cause."*
10. **LLM (optional)** - receives only pre-computed facts; output must be valid JSON (Pydantic), may not introduce numbers absent from the facts, and must keep the insufficient-evidence statement. Any failure -> deterministic fallback. Core analytics need no API key.
11. **Recommendations** - templated per hypothesis with priority, monitoring period, verification requirements; never claims an action was performed.
12. **Impact** - complaint counts 30/60 days before vs after action date; "Impact assessment pending sufficient observation data." until enough follow-up; correlation caveat always shown.

## Evaluation honesty
Classifier/similarity metrics are computed on synthetic template-generated text and come out near 100% - this reflects the simplicity of the synthetic data, **not** real-world accuracy. Root-cause acceptance and time-to-identify require human review / deployment data and are placeholders.
