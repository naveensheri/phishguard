from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, Field, field_validator

RiskLevel = Literal["SAFE", "SUSPICIOUS", "DANGEROUS"]
Severity = Literal["low", "medium", "high"]


class URLAnalyzeRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=2048)

    @field_validator("url")
    @classmethod
    def not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("url must not be empty")
        return v


class MessageAnalyzeRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=20000)
    sender: Optional[str] = Field(default=None, max_length=320)
    store_raw_content: bool = False

    @field_validator("message")
    @classmethod
    def not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("message must not be empty")
        return v


class DetectionFactor(BaseModel):
    label: str
    detail: str
    weight: int
    severity: Severity


class MLResult(BaseModel):
    available: bool
    prediction: Optional[str] = None
    confidence: Optional[float] = None
    score: Optional[int] = None
    top_features: list[str] = []
    note: Optional[str] = None


class AnalysisResult(BaseModel):
    scan_id: str
    input_type: Literal["url", "message", "domain"]
    target: str
    risk_score: int
    risk_level: RiskLevel
    confidence: float
    rule_based_score: int
    ml: MLResult
    reasons: list[DetectionFactor]
    indicators: list[str]
    recommended_action: str
    timestamp: datetime


class ScanSummary(BaseModel):
    id: str
    input_type: str
    target: str
    risk_score: int
    risk_level: str
    created_at: datetime
    model_config = {"from_attributes": True}


class ScanDetail(ScanSummary):
    confidence: float
    rule_based_score: Optional[int] = None
    ml_score: Optional[int] = None
    ml_prediction: Optional[str] = None
    ml_confidence: Optional[float] = None
    reasons: Optional[list] = None
    indicators: Optional[list] = None
    recommended_action: Optional[str] = None


class DashboardStats(BaseModel):
    total_scans: int
    threats_detected: int
    safe_count: int
    high_risk_count: int
    risk_distribution: dict[str, int]
    scan_activity: list[dict]
    top_indicators: list[dict]


class ThreatIntelResponse(BaseModel):
    source: Literal["external", "local"]
    known_malicious_domains: list[str]
    recent_threats: list[ScanSummary]
    common_indicators: list[dict]
    risk_distribution: dict[str, int]
    note: Optional[str] = None
