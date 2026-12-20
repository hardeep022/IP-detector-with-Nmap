from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class FindingBase(BaseModel):
    title: str
    description: str
    severity: str # Critical, High, Medium, Low, Informational
    risk_score: float = 0.0
    confidence: str = "High" # High, Medium, Low
    evidence: Optional[str] = None
    impact: Optional[str] = None
    recommendation: Optional[str] = None
    source: str = "rule_engine" # scanner, rule_engine, manual, ai, simulated
    status: str = "open" # open, investigating, confirmed, false_positive, resolved

class FindingCreate(FindingBase):
    target_id: int
    port_id: Optional[int] = None
    rule_id: Optional[str] = None

class FindingUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    severity: Optional[str] = None
    risk_score: Optional[float] = None
    confidence: Optional[str] = None
    status: Optional[str] = None
    recommendation: Optional[str] = None

class FindingOut(FindingBase):
    id: int
    project_id: int
    target_id: int
    port_id: Optional[int] = None
    rule_id: Optional[str] = None
    fingerprint: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    target_host: Optional[str] = None
    project_name: Optional[str] = None
    port_number: Optional[int] = None
    port_service: Optional[str] = None
    cvss_score: Optional[float] = None
    calculated_risk_score: Optional[float] = None

    class Config:
        from_attributes = True

class RiskBreakdownOut(BaseModel):
    finding_id: int
    severity: str
    severity_weight: float
    cvss_score: float
    cvss_component: float
    exposure_level: str
    exposure_weight: float
    service_importance: float
    confidence_score: float
    final_risk_score: float
    risk_level: str
    formula_explanation: str
    score_breakdown: Optional[dict] = None
