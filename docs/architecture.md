# Architecture

```
React + TS + Tailwind (Vercel)
        | REST /api/v1 (axios)
FastAPI (Render / Docker) ---- optional ----> Gemini (explanations only, validated)
   |-- api/ (routers) -> services/ -> repositories/ -> SQLAlchemy -> PostgreSQL (Neon) | SQLite (local)
   '-- ml/ (pure pandas/numpy/sklearn, unit-testable): preprocessing, embeddings, classification,
       clustering, recurrence, root_cause, recommendations, pipeline.py
```
Key decisions: analytics are deterministic and independent of the LLM; ML modules do not import the web framework; derived tables are rebuilt on each processing run while interventions persist (cluster IDs are stable hashes of district|ward|category).
Governance: aggregated locations, PII redaction, hypotheses labelled, no officer ranking, audit log table, upload validation (type, size, rows, formula-injection stripping).
Assumptions: no authentication (P2); "today" for trends = latest complaint date in the data; SQLite for local dev.
