from datetime import date, datetime

from sqlalchemy import (Boolean, CheckConstraint, Date, DateTime, Float, ForeignKey, Index, Integer, LargeBinary,
                        String, Text, func)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Complaint(Base):
    __tablename__ = "complaints"
    __table_args__ = (
        CheckConstraint("status IN ('Open','Resolved','Reopened')", name="ck_complaint_status"),
        CheckConstraint("reopen_count >= 0", name="ck_complaint_reopen"),
        Index("ix_complaint_group", "district", "ward", "category_id"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    ref_id: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    description: Mapped[str] = mapped_column(Text)
    language: Mapped[str] = mapped_column(String(20), default="English")
    department_id: Mapped[int | None] = mapped_column(ForeignKey("departments.id"), nullable=True, index=True)
    category_id: Mapped[int | None] = mapped_column(ForeignKey("service_categories.id"), nullable=True, index=True)
    state: Mapped[str] = mapped_column(String(60), default="", index=True)
    district: Mapped[str] = mapped_column(String(60), index=True)
    ward: Mapped[str] = mapped_column(String(60), index=True)  # aggregated location only
    complaint_date: Mapped[date] = mapped_column(Date, index=True)
    status: Mapped[str] = mapped_column(String(12), default="Open", index=True)
    resolution_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    resolution_action: Mapped[str] = mapped_column(String(200), default="")
    reopen_count: Mapped[int] = mapped_column(Integer, default=0)
    predicted_category: Mapped[str | None] = mapped_column(String(60), nullable=True)
    predicted_confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    category_corrected: Mapped[bool] = mapped_column(Boolean, default=False)
    urgency: Mapped[str | None] = mapped_column(String(10), nullable=True)
    cluster_id: Mapped[str | None] = mapped_column(ForeignKey("clusters.id"), nullable=True, index=True)
    embedding: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True)
    is_synthetic: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
