from pydantic import BaseModel, ConfigDict


class ClusterSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    title: str
    category_code: str
    department: str
    state: str = ""
    district: str
    ward: str
    size: int
    risk_score: int
    risk_level: str
    metrics: dict
