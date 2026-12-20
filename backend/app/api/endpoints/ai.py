import json
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from app.database.session import get_db
from app.database import models
from app.services.ai.service import AIServiceManager
from app.services.ai.schemas import AIQuestionRequest, AIQuestionResponse, ProjectSummarySchema

router = APIRouter()

class AnalyzeBodyReq(BaseModel):
    finding_id: int
    context_notes: Optional[str] = None


def parse_limitations_json(val: Optional[str]) -> List[str]:
    """
    Safely parse limitations field into a list of strings regardless of database format.
    Handles valid JSON list, plain text string, null/None, and empty values.
    """
    if not val:
        return []
    try:
        parsed = json.loads(val)
        if isinstance(parsed, list):
            return [str(x) for x in parsed]
        if isinstance(parsed, str):
            return [parsed]
        return [str(parsed)]
    except Exception:
        return [val]


@router.post("/findings/{finding_id}/ai-analysis")
async def analyze_finding_path(finding_id: int, db: Session = Depends(get_db)):
    try:
        record = await AIServiceManager.analyze_and_persist_finding(db, finding_id, is_regeneration=False)
        return {
            "id": record.id,
            "finding_id": record.finding_id,
            "provider": record.provider,
            "model_name": record.model_name,
            "summary": record.summary,
            "why_it_matters": record.why_it_matters,
            "impact": record.impact,
            "evidence_interpretation": record.evidence_interpretation,
            "recommendation": record.recommendation,
            "next_step": record.next_step,
            "suggested_severity": record.suggested_severity,
            "severity_reason": record.severity_reason,
            "confidence_assessment": record.confidence_assessment,
            "limitations": parse_limitations_json(record.limitations),
            "created_at": record.created_at,
            "observed_fact": record.observed_fact,
            "real_world_example": record.real_world_example,
            "hypothetical_attack_scenario": record.hypothetical_attack_scenario,
            "business_impact": record.business_impact,
            "what_was_not_proven": record.what_was_not_proven
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=429, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analyze-finding")
async def analyze_finding_body(req: AnalyzeBodyReq, db: Session = Depends(get_db)):
    return await analyze_finding_path(req.finding_id, db)

@router.get("/findings/{finding_id}/ai-analysis")
def get_finding_ai_history(finding_id: int, db: Session = Depends(get_db)):
    records = db.query(models.AIAnalysis).filter(
        models.AIAnalysis.finding_id == finding_id
    ).order_by(models.AIAnalysis.created_at.desc()).all()

    res = []
    for r in records:
        res.append({
            "id": r.id,
            "finding_id": r.finding_id,
            "provider": r.provider,
            "model_name": r.model_name,
            "summary": r.summary,
            "why_it_matters": r.why_it_matters,
            "impact": r.impact,
            "evidence_interpretation": r.evidence_interpretation,
            "recommendation": r.recommendation,
            "next_step": r.next_step,
            "suggested_severity": r.suggested_severity,
            "severity_reason": r.severity_reason,
            "confidence_assessment": r.confidence_assessment,
            "limitations": parse_limitations_json(r.limitations),
            "is_latest": r.is_latest,
            "created_at": r.created_at,
            "observed_fact": r.observed_fact,
            "real_world_example": r.real_world_example,
            "hypothetical_attack_scenario": r.hypothetical_attack_scenario,
            "business_impact": r.business_impact,
            "what_was_not_proven": r.what_was_not_proven
        })
    return res

@router.post("/findings/{finding_id}/ai-analysis/regenerate")
async def regenerate_finding_ai_analysis(finding_id: int, db: Session = Depends(get_db)):
    try:
        record = await AIServiceManager.analyze_and_persist_finding(db, finding_id, is_regeneration=True)
        return {
            "id": record.id,
            "finding_id": record.finding_id,
            "provider": record.provider,
            "model_name": record.model_name,
            "summary": record.summary,
            "why_it_matters": record.why_it_matters,
            "impact": record.impact,
            "evidence_interpretation": record.evidence_interpretation,
            "recommendation": record.recommendation,
            "next_step": record.next_step,
            "suggested_severity": record.suggested_severity,
            "severity_reason": record.severity_reason,
            "confidence_assessment": record.confidence_assessment,
            "limitations": parse_limitations_json(record.limitations),
            "created_at": record.created_at,
            "observed_fact": record.observed_fact,
            "real_world_example": record.real_world_example,
            "hypothetical_attack_scenario": record.hypothetical_attack_scenario,
            "business_impact": record.business_impact,
            "what_was_not_proven": record.what_was_not_proven
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/projects/{project_id}/ai-summary", response_model=ProjectSummarySchema)
async def generate_project_ai_summary(project_id: int, db: Session = Depends(get_db)):
    proj = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found.")

    targets = db.query(models.Target).filter(models.Target.project_id == project_id).all()
    findings = db.query(models.Finding).filter(models.Finding.project_id == project_id).all()

    findings_summary = [
        {"id": f.id, "title": f.title, "severity": f.severity, "risk_score": f.risk_score}
        for f in findings
    ]

    provider = AIServiceManager.get_provider()
    res = await provider.summarize_project(
        project_name=proj.name,
        total_targets=len(targets),
        total_findings=len(findings),
        findings_summary=findings_summary
    )
    return res

@router.post("/projects/{project_id}/ai-question", response_model=AIQuestionResponse)
async def ask_ai_project_question(project_id: int, req: AIQuestionRequest, db: Session = Depends(get_db)):
    proj = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found.")

    findings = db.query(models.Finding).filter(models.Finding.project_id == project_id).all()
    findings_summary = [
        {"id": f.id, "title": f.title, "severity": f.severity, "risk_score": f.risk_score}
        for f in findings
    ]

    provider = AIServiceManager.get_provider()
    res = await provider.answer_question(
        project_name=proj.name,
        question=req.question,
        context_findings=findings_summary
    )
    return res

@router.get("/projects/{project_id}/ai-analyses")
def get_project_ai_analyses(project_id: int, db: Session = Depends(get_db)):
    findings = db.query(models.Finding).filter(models.Finding.project_id == project_id).all()
    finding_ids = [f.id for f in findings]
    
    if not finding_ids:
        return []

    records = db.query(models.AIAnalysis).filter(
        models.AIAnalysis.finding_id.in_(finding_ids)
    ).order_by(models.AIAnalysis.created_at.desc()).all()

    res = []
    for r in records:
        res.append({
            "id": r.id,
            "finding_id": r.finding_id,
            "provider": r.provider,
            "model_name": r.model_name,
            "summary": r.summary,
            "is_latest": r.is_latest,
            "created_at": r.created_at
        })
    return res
