from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class AIAnalysisReq(BaseModel):
    finding_id: int
    context_notes: Optional[str] = None

class AIAnalysisOut(BaseModel):
    id: Optional[int] = None
    finding_id: int
    provider: str = "mock"
    summary: str
    why_it_matters: str
    impact: str
    recommendation: str
    next_step: str
    created_at: Optional[datetime] = None

    # Real-World Storytelling Fields
    observed_fact: Optional[str] = None
    real_world_example: Optional[str] = None
    hypothetical_attack_scenario: Optional[str] = None
    business_impact: Optional[str] = None
    what_was_not_proven: Optional[str] = None

    # Compat fields
    executive_explanation: Optional[str] = None
    evidence_interpretation: Optional[str] = None
    potential_impact: Optional[str] = None
    recommended_remediation: Optional[str] = None
    suggested_next_step: Optional[str] = None
    is_mock: bool = True

    class Config:
        from_attributes = True

class AIAnalysisRes(AIAnalysisOut):
    pass
