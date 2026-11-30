from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class RootCauseReport(Base):
    __tablename__ = "root_cause_reports"
    id: Mapped[int] = mapped_column(primary_key=True)
    cluster_id: Mapped[str] = mapped_column(ForeignKey("clusters.id", ondelete="CASCADE"), index=True)
    hypothesis: Mapped[dict] = mapped_column(JSON)
    confidence: Mapped[str] = mapped_column(String(20))
    narrative: Mapped[dict] = mapped_column(JSON)
    source: Mapped[str] = mapped_column(String(20), default="rules")  # rules | llm
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class RootCauseReview(Base):
    __tablename__ = "root_cause_reviews"
    __table_args__ = (CheckConstraint(
        "decision IN ('accepted','rejected','needs_revision')", name="ck_root_cause_review_decision"
    ),)
    id: Mapped[int] = mapped_column(primary_key=True)
    cluster_id: Mapped[str] = mapped_column(ForeignKey("clusters.id", ondelete="CASCADE"), index=True)
    decision: Mapped[str] = mapped_column(String(20), index=True)
    note: Mapped[str] = mapped_column(Text, default="")
    hypothesis_snapshot: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Recommendation(Base):
    __tablename__ = "recommendations"
    id: Mapped[int] = mapped_column(primary_key=True)
    cluster_id: Mapped[str] = mapped_column(ForeignKey("clusters.id", ondelete="CASCADE"), index=True)
    issue: Mapped[str] = mapped_column(String(200))
    evidence: Mapped[list] = mapped_column(JSON)
    probable_cause: Mapped[str] = mapped_column(Text)
    recommended_action: Mapped[str] = mapped_column(Text)
    priority: Mapped[str] = mapped_column(String(10), index=True)
    expected_outcome: Mapped[str] = mapped_column(Text)
    monitoring_period_days: Mapped[int] = mapped_column(Integer)
    verification_requirements: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class AnalysisLog(Base):
    """Audit trail of analytical decisions (clustering runs, LLM use/fallback, etc.)."""
    __tablename__ = "analysis_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    event: Mapped[str] = mapped_column(String(80))
    detail: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
