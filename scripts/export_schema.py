"""Print the PostgreSQL DDL generated from the SQLAlchemy models.
Usage: python -m scripts.export_schema > ../docs/schema.sql
"""
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateIndex, CreateTable

from app import models  # noqa: F401
from app.core.database import Base

for t in Base.metadata.sorted_tables:
    print(str(CreateTable(t).compile(dialect=postgresql.dialect())).strip() + ";\n")
    for ix in t.indexes:
        print(str(CreateIndex(ix).compile(dialect=postgresql.dialect())).strip() + ";")
    print()
