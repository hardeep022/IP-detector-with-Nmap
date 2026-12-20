import json
import httpx
from typing import Dict, Any, List
from app.services.ai.provider import AIProvider
from app.services.ai.schemas import AIAnalysisSchema, ProjectSummarySchema, AIQuestionResponse
from app.services.ai.prompts import SYSTEM_DEFENSIVE_ANALYST_PROMPT, build_finding_analysis_prompt
from app.services.ai.mock_provider import MockAIProvider

class OpenAIProvider(AIProvider):

    def __init__(self, api_key: str, model_name: str = "gpt-4o-mini"):
        self.api_key = api_key
        self.model_name = model_name
        self.mock_fallback = MockAIProvider()

    async def _call_openai(self, prompt: str) -> str:
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": SYSTEM_DEFENSIVE_ANALYST_PROMPT},
                {"role": "user", "content": prompt}
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.2
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, headers=headers, json=payload)
            if resp.status_code != 200:
                raise RuntimeError(f"OpenAI API error ({resp.status_code}): {resp.text}")
            data = resp.json()
            return data["choices"][0]["message"]["content"]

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
        if not self.api_key:
            return await self.mock_fallback.analyze_finding(
                project_name, target_host, target_type, title, description, severity, risk_score, confidence, port_str, evidence, rule_id
            )

        prompt = build_finding_analysis_prompt(
            project_name, target_host, target_type, title, description, severity, risk_score, confidence, port_str, evidence, rule_id
        )

        try:
            raw_json = await self._call_openai(prompt)
            data = json.loads(raw_json)
            return AIAnalysisSchema.parse_obj(data)
        except Exception:
            return await self.mock_fallback.analyze_finding(
                project_name, target_host, target_type, title, description, severity, risk_score, confidence, port_str, evidence, rule_id
            )

    async def summarize_project(
        self,
        project_name: str,
        total_targets: int,
        total_findings: int,
        findings_summary: List[Dict[str, Any]]
    ) -> ProjectSummarySchema:
        if not self.api_key:
            return await self.mock_fallback.summarize_project(project_name, total_targets, total_findings, findings_summary)

        prompt = f"Summarize project '{project_name}' ({total_targets} targets, {total_findings} findings):\n{json.dumps(findings_summary)}"
        try:
            raw_json = await self._call_openai(prompt)
            data = json.loads(raw_json)
            return ProjectSummarySchema.parse_obj(data)
        except Exception:
            return await self.mock_fallback.summarize_project(project_name, total_targets, total_findings, findings_summary)

    async def answer_question(
        self,
        project_name: str,
        question: str,
        context_findings: List[Dict[str, Any]]
    ) -> AIQuestionResponse:
        if not self.api_key:
            return await self.mock_fallback.answer_question(project_name, question, context_findings)

        prompt = f"Answer analyst question '{question}' for Project '{project_name}' using findings:\n{json.dumps(context_findings)}"
        try:
            raw_json = await self._call_openai(prompt)
            data = json.loads(raw_json)
            return AIQuestionResponse.parse_obj(data)
        except Exception:
            return await self.mock_fallback.answer_question(project_name, question, context_findings)
