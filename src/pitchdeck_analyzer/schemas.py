from pydantic import BaseModel, Field
from typing import Optional, Literal


class MetricEvidence(BaseModel):
    value: Optional[float] = None
    currency: Optional[str] = None
    unit: Optional[str] = None
    period: Optional[str] = None
    metric_label: str = Field(description="Metric name as written or interpreted from the deck")
    page: Optional[int] = Field(default=None, description="1-based PDF page number")
    evidence: str = Field(description="Short exact quote or close supporting text from the slide")
    confidence: Literal["high", "medium", "low"] = "medium"


class PitchDeckExtraction(BaseModel):
    company_name: Optional[str] = None
    revenue_metrics: list[MetricEvidence] = Field(default_factory=list)
    user_metrics: list[MetricEvidence] = Field(default_factory=list)
    funding_asks: list[MetricEvidence] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)
