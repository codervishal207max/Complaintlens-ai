from pydantic import BaseModel


class Totals(BaseModel):
    total: int
    resolved: int
    open: int
    reopened: int
    repeat_rate: float
    avg_resolution_days: float | None
    high_risk_clusters: int
