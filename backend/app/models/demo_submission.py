from datetime import date, datetime

from sqlalchemy import Date, DateTime, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class DemoSubmission(Base):
    __tablename__ = "demo_submissions"
    __table_args__ = (Index("ix_demo_submission_owner_tracking", "owner_uid", "tracking_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    tracking_id: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    owner_uid: Mapped[str] = mapped_column(String(128), index=True)
    category: Mapped[str | None] = mapped_column(String(60), nullable=True)
    state: Mapped[str] = mapped_column(String(60), default="")
    district: Mapped[str] = mapped_column(String(60))
    area: Mapped[str] = mapped_column(String(60))
    complaint_date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(12), default="Open")
    resolution_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    resolution_action: Mapped[str] = mapped_column(String(200), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
