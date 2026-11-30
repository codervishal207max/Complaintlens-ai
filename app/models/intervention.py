from datetime import date, datetime

from sqlalchemy import CheckConstraint, Date, DateTime, Float, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Intervention(Base):
    __tablename__ = "interventions"
    __table_args__ = (CheckConstraint("status IN ('Planned','In Progress','Completed','Verified','Cancelled')",
                                      name="ck_intervention_status"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    cluster_id: Mapped[str] = mapped_column(ForeignKey("clusters.id"), index=True)
    intervention_type: Mapped[str] = mapped_column(String(80))
    description: Mapped[str] = mapped_column(Text)
    department: Mapped[str] = mapped_column(String(120))
    action_date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), default="Planned", index=True)
    verification_notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class InterventionMonitoring(Base):
    __tablename__ = "intervention_monitoring"
    id: Mapped[int] = mapped_column(primary_key=True)
    intervention_id: Mapped[int] = mapped_column(ForeignKey("interventions.id", ondelete="CASCADE"), index=True)
    window_days: Mapped[int] = mapped_column(Integer)
    before_count: Mapped[int] = mapped_column(Integer)
    after_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    change_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    snapshot: Mapped[dict] = mapped_column(JSON, default=dict)
    recorded_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
