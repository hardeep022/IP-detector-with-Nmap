from abc import ABC, abstractmethod
from typing import Dict, Any, List
from app.services.ai.schemas import AIAnalysisSchema, ProjectSummarySchema, AIQuestionResponse

class AIProvider(ABC):

    @abstractmethod
    async def analyze_finding(
        self,
        project_name: str,
        target_host: str,
        target_type: str,
        title: str,
        description: str,
        severity: str,
        risk_score: float,
        confidence: str,
        port_str: str,
        evidence: str,
        rule_id: str
    ) -> AIAnalysisSchema:
        pass

    @abstractmethod
    async def summarize_project(
        self,
        project_name: str,
        total_targets: int,
        total_findings: int,
        findings_summary: List[Dict[str, Any]]
    ) -> ProjectSummarySchema:
        pass

    @abstractmethod
    async def answer_question(
        self,
        project_name: str,
        question: str,
        context_findings: List[Dict[str, Any]]
    ) -> AIQuestionResponse:
        pass
