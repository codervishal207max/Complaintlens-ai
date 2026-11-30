Schema is created automatically via SQLAlchemy create_all on startup.
Generate PostgreSQL DDL with: python -m scripts.export_schema > ../docs/schema.sql
For production schema evolution, add Alembic (not included in this MVP).
