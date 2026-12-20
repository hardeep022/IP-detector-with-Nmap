from pydantic import BaseModel, Field
from typing import List, Optional

class AIAnalysisSchema(BaseModel):
    summary: str = Field(description="Executive summary of the observed vulnerability")
    observed_fact: str = Field(default="", description="Strict factual observation from Nmap and detection rules without assumptions")
    why_it_matters: str = Field(description="Operational security explanation of why this finding is significant")
    real_world_example: str = Field(default="", description="Concise realistic story (100-180 words) using a generic organization to illustrate the risk")
    hypothetical_attack_scenario: str = Field(default="", description="Hypothetical progression scenario using conditional language (could, might, potentially)")
    business_impact: str = Field(default="", description="Potential real-world business and operational consequences")
    potential_impact: str = Field(description="Potential impact if exploited in a lab environment")
    evidence_interpretation: str = Field(description="Interpretation of scanner facts vs inferences")
    recommended_action: str = Field(description="Actionable defensive remediation steps")
    what_was_not_proven: str = Field(default="", description="Explicit statement of what this assessment did NOT demonstrate or prove")
    next_investigation_step: str = Field(description="Recommended safe manual verification or investigation step")
    severity_assessment: str = Field(default="Medium", description="Low, Medium, High, Critical, or Informational")
    severity_reason: str = Field(description="Explanation for the suggested severity assessment")
    confidence_assessment: str = Field(default="High", description="Low, Medium, or High")
    limitations: List[str] = Field(default_factory=list, description="Explicit boundaries and limitations of the AI analysis")

class ProjectSummarySchema(BaseModel):
    executive_summary: str
    overall_risk_assessment: str
    top_findings: List[str]
    most_important_observations: List[str]
    recommended_priorities: List[str]
    limitations: List[str]

class AIQuestionRequest(BaseModel):
    question: str

class AIQuestionResponse(BaseModel):
    answer: str
    supporting_findings: List[str] = []
    limitations: List[str] = []
