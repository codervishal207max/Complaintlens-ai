from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class RootCauseOut(BaseModel):
    cluster_id: str
    hypothesis: dict
    confidence: str
    narrative: dict
    source: str
    disclaimer: str = ("AI-generated root causes are hypotheses based on complaint data. "
                       "This system supports, and does not replace, human decision-making.")


class RootCauseReviewCreate(BaseModel):
    decision: Literal["accepted", "rejected", "needs_revision"]
    note: str = Field(default="", max_length=2000)


class RootCauseReviewOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    cluster_id: str
    decision: Literal["accepted", "rejected", "needs_revision"]
    note: str
    hypothesis_snapshot: dict
    created_at: datetime
    identity_verified: bool = False
    disclaimer: str = "Prototype feedback is not linked to a verified officer identity."
