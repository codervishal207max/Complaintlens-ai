from datetime import date

from pydantic import BaseModel, Field, field_validator

CATEGORIES = ["water_supply", "streetlight", "road_damage", "garbage_collection", "drainage", "electricity",
              "document_delay"]


class ComplaintCreate(BaseModel):
    description: str = Field(min_length=5, max_length=2000)
    department: str | None = Field(default=None, max_length=120)
    category: str | None = Field(default=None, max_length=60)
    state: str = Field(default="", max_length=60)
    district: str = Field(min_length=2, max_length=60)
    ward: str = Field(min_length=1, max_length=60)  # aggregated location only
    complaint_date: date = Field(default_factory=date.today)
    is_synthetic: bool = False

    @field_validator("category")
    @classmethod
    def _cat(cls, v):
        if v and v not in CATEGORIES:
            raise ValueError(f"category must be one of {CATEGORIES}")
        return v or None


class CategoryCorrection(BaseModel):
    category: str

    @field_validator("category")
    @classmethod
    def _cat(cls, v):
        if v not in CATEGORIES:
            raise ValueError(f"category must be one of {CATEGORIES}")
        return v


class SimilarQuery(BaseModel):
    text: str = Field(min_length=3, max_length=2000)
    k: int = Field(default=8, ge=1, le=50)
    threshold: float = Field(default=0.55, ge=0.0, le=1.0)
