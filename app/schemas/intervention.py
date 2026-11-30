from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Status = Literal["Planned", "In Progress", "Completed", "Verified", "Cancelled"]


class InterventionCreate(BaseModel):
    cluster_id: str = Field(min_length=3, max_length=20)
    intervention_type: str = Field(min_length=2, max_length=80)
    description: str = Field(min_length=5, max_length=2000)
    department: str = Field(min_length=2, max_length=120)
    action_date: date
    status: Status = "Planned"
    verification_notes: str = Field(default="", max_length=2000)


class StatusUpdate(BaseModel):
    status: Status
    verification_notes: str | None = Field(default=None, max_length=2000)


class InterventionOut(InterventionCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
