import os
import time
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.database import models
from app.services.ai.provider import AIProvider
from app.services.ai.mock_provider import MockAIProvider
from app.services.ai.openai_provider import OpenAIProvider
from app.services.activity_service import ActivityService

# Rate limiting cooldown cache: resource_key -> timestamp
_COOLDOWN_CACHE: Dict[str, float] = {}
COOLDOWN_SECONDS = 3.0

class AIServiceManager:

    @staticmethod
    def get_provider() -> AIProvider:
        provider_name = os.getenv("AI_PROVIDER", "mock").lower()
        api_key = os.getenv("AI_API_KEY", "").strip()
        model_name = os.getenv("AI_MODEL", "gpt-4o-mini").strip()

        if provider_name == "openai" and api_key:
            return OpenAIProvider(api_key=api_key, model_name=model_name)
        else:
            return MockAIProvider()

    @classmethod
    def check_rate_limit(cls, resource_key: str, skip_rate_limit: bool = False):
        if skip_rate_limit:
            return
        now = time.time()
        last = _COOLDOWN_CACHE.get(resource_key, 0.0)
        if now - last < COOLDOWN_SECONDS:
            remaining = round(COOLDOWN_SECONDS - (now - last), 1)
            raise RuntimeError(f"Rate limit exceeded. Please wait {remaining}s before requesting analysis again.")
        _COOLDOWN_CACHE[resource_key] = now

    @classmethod
    async def analyze_and_persist_finding(cls, db: Session, finding_id: int, is_regeneration: bool = False, skip_rate_limit: bool = False) -> models.AIAnalysis:
        cls.check_rate_limit(f"finding_{finding_id}", skip_rate_limit=skip_rate_limit)

        from app.services.ai.context_builder import AIContextBuilder
        from app.services.ai.validator import AIValidator

        # 1. Build and validate authoritative context directly from database
        context = AIContextBuilder.build_from_finding(db, finding_id)
        AIValidator.validate_input_context(context)

        port_svc = f"{context.port}/{context.service}" if context.port else context.service

        provider = cls.get_provider()
        res = await provider.analyze_finding(
            project_name=context.project_name,
            target_host=context.target_host,
            target_type=context.target_type,
            title=context.finding_title,
            description=context.finding_description,
            severity=context.finding_severity,
            risk_score=context.risk_score,
            confidence=context.confidence,
            port_str=port_svc,
            evidence=context.evidence or "",
            rule_id=context.rule_id
        )

        # 2. Output Factuality Validation (Part 13)
        is_valid, val_errors = AIValidator.validate_output(context, res)
        if not is_valid:
            # Enforce factuality if output contradicted source data
            err_details = "; ".join(val_errors)
            raise ValueError(f"AI Output Factuality Validation Failed: {err_details}")

        # Mark previous analyses as is_latest = False
        db.query(models.AIAnalysis).filter(
            models.AIAnalysis.finding_id == context.finding_id,
            models.AIAnalysis.is_latest == True
        ).update({"is_latest": False})
        db.commit()

        provider_name = os.getenv("AI_PROVIDER", "mock")
        model_name = os.getenv("AI_MODEL", "gpt-4o-mini")

        import json
        ai_record = models.AIAnalysis(
            finding_id=context.finding_id,
            provider=provider_name,
            model_name=model_name,
            summary=res.summary,
            why_it_matters=res.why_it_matters,
            impact=res.potential_impact,
            evidence_interpretation=res.evidence_interpretation,
            recommendation=res.recommended_action,
            next_step=res.next_investigation_step,
            suggested_severity=res.severity_assessment,
            severity_reason=res.severity_reason,
            confidence_assessment=res.confidence_assessment,
            limitations=json.dumps(res.limitations),
            is_latest=True,
            # Storytelling fields
            observed_fact=res.observed_fact,
            real_world_example=res.real_world_example,
            hypothetical_attack_scenario=res.hypothetical_attack_scenario,
            business_impact=res.business_impact,
            what_was_not_proven=res.what_was_not_proven
        )
        db.add(ai_record)
        db.commit()
        db.refresh(ai_record)

        ActivityService.log_event(
            db,
            context.project_id,
            "ai_analyzed",
            f"AI analysis completed for finding #{context.finding_id} ({context.finding_title})"
        )
        return ai_record
