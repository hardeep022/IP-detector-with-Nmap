from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database.session import get_db
from app.database import models
from app.schemas.finding import FindingCreate, FindingUpdate, FindingOut, RiskBreakdownOut
from app.services.finding_engine import FindingEngine
from app.services.risk_engine import RiskEngine
from app.services.activity_service import ActivityService
from app.rules import RuleRegistry

router = APIRouter()

@router.get("", response_model=List[FindingOut])
@router.get("/", response_model=List[FindingOut])
def get_all_findings(
    project_id: Optional[int] = Query(None),
    target_id: Optional[int] = Query(None),
    severity: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    source: Optional[str] = Query(None),
    rule_id: Optional[str] = Query(None),
    confidence: Optional[str] = Query(None),
    sort_by: Optional[str] = Query("risk_score_desc"),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(models.Finding)
    if project_id:
        query = query.filter(models.Finding.project_id == project_id)
    if target_id:
        query = query.filter(models.Finding.target_id == target_id)
    if severity and severity != "ALL":
        query = query.filter(models.Finding.severity.ilike(severity))
    if status and status != "ALL":
        query = query.filter(models.Finding.status.ilike(status))
    if source and source != "ALL":
        if source.upper() == "SIMULATED":
            query = query.filter(models.Finding.source.ilike("%SIMULATED%"))
        else:
            query = query.filter(models.Finding.source.ilike(f"%{source}%"))
    if rule_id and rule_id != "ALL":
        query = query.filter(models.Finding.rule_id == rule_id)
    if confidence and confidence != "ALL":
        query = query.filter(models.Finding.confidence.ilike(confidence))
    if search:
        query = query.filter(
            (models.Finding.title.ilike(f"%{search}%")) | (models.Finding.description.ilike(f"%{search}%"))
        )

    # Sorting
    if sort_by == "newest":
        query = query.order_by(models.Finding.created_at.desc())
    elif sort_by == "oldest":
        query = query.order_by(models.Finding.created_at.asc())
    elif sort_by == "severity":
        query = query.order_by(models.Finding.severity.asc())
    else:
        query = query.order_by(models.Finding.risk_score.desc())

    findings = query.all()
    res = []
    for f in findings:
        out = FindingOut.from_orm(f)
        out.target_host = f.target.host if f.target else "192.168.56.10"
        out.project_name = f.project.name if f.project else "Default Project"
        out.port_number = f.port.port if f.port else None
        out.port_service = f.port.service if f.port else None
        out.cvss_score = round(f.risk_score / 10.0, 1)
        out.calculated_risk_score = f.risk_score
        res.append(out)
    return res

@router.get("/rules/all")
@router.get("/rules")
def get_rules():
    rules = RuleRegistry.get_all_rules()
    return [
        {
            "rule_id": r.rule_id,
            "name": r.name,
            "description": r.description,
            "category": r.category,
            "severity": r.severity,
            "confidence": r.confidence,
            "recommendation": r.recommendation,
            "enabled": r.enabled
        }
        for r in rules
    ]

@router.get("/rules/{rule_id}")
def get_rule_detail(rule_id: str):
    r = RuleRegistry.get_rule(rule_id)
    if not r:
        raise HTTPException(status_code=404, detail=f"Rule '{rule_id}' not found.")
    return {
        "rule_id": r.rule_id,
        "name": r.name,
        "description": r.description,
        "category": r.category,
        "severity": r.severity,
        "confidence": r.confidence,
        "recommendation": r.recommendation,
        "enabled": r.enabled
    }

@router.get("/project/{project_id}/risk-summary")
def get_project_risk_summary(project_id: int, db: Session = Depends(get_db)):
    findings = db.query(models.Finding).filter(models.Finding.project_id == project_id).all()
    total = len(findings)
    crit = sum(1 for f in findings if f.severity.upper() == "CRITICAL")
    high = sum(1 for f in findings if f.severity.upper() == "HIGH")
    med = sum(1 for f in findings if f.severity.upper() == "MEDIUM")
    low = sum(1 for f in findings if f.severity.upper() == "LOW")
    info = sum(1 for f in findings if f.severity.upper() in ["INFORMATIONAL", "INFO"])

    avg_score = round(sum(f.risk_score for f in findings) / max(total, 1), 1)

    return {
        "project_id": project_id,
        "total_findings": total,
        "average_risk_score": avg_score,
        "critical_count": crit,
        "high_count": high,
        "medium_count": med,
        "low_count": low,
        "informational_count": info
    }

@router.get("/project/{project_id}", response_model=List[FindingOut])
def get_project_findings(
    project_id: int,
    severity: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    source: Optional[str] = Query(None),
    rule_id: Optional[str] = Query(None),
    confidence: Optional[str] = Query(None),
    sort_by: Optional[str] = Query("risk_score_desc"),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    return get_all_findings(
        project_id=project_id,
        target_id=None,
        severity=severity,
        status=status,
        source=source,
        rule_id=rule_id,
        confidence=confidence,
        sort_by=sort_by,
        search=search,
        db=db
    )

@router.post("/scan/{scan_id}/analyze")
def analyze_scan_findings(scan_id: int, db: Session = Depends(get_db)):
    scan = db.query(models.Scan).filter(models.Scan.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=404, detail=f"Scan #{scan_id} not found.")

    if scan.status.upper() != "COMPLETED":
        raise HTTPException(status_code=400, detail="Scan must be in 'Completed' status before running rule analysis.")

    generated = FindingEngine.evaluate_scan(db, scan_id)
    count = len(generated)

    if count > 0:
        msg = f"Analysis completed — {count} rule-based findings generated."
    else:
        msg = "No rule-based findings were identified from the available observations."

    return {
        "status": "success",
        "message": msg,
        "findings_generated": count,
        "scan_id": scan_id
    }

@router.post("/{finding_id}/recalculate-risk", response_model=FindingOut)
def recalculate_finding_risk(finding_id: int, db: Session = Depends(get_db)):
    f = db.query(models.Finding).filter(models.Finding.id == finding_id).first()
    if not f:
        raise HTTPException(status_code=404, detail="Finding not found.")

    svc_name = f.port.service if f.port else ""
    risk_res = RiskEngine.calculate_risk_score(
        severity=f.severity,
        cvss_score=round(f.risk_score / 10.0, 1),
        exposure_level="High" if (f.target and f.target.authorized) else "Medium",
        service_name=svc_name,
        confidence_score=f.confidence
    )
    f.risk_score = risk_res["final_risk_score"]
    db.commit()
    db.refresh(f)

    out = FindingOut.from_orm(f)
    out.target_host = f.target.host if f.target else "N/A"
    return out

@router.post("/project/{project_id}", response_model=FindingOut)
def create_project_finding(project_id: int, finding_in: FindingCreate, db: Session = Depends(get_db)):
    proj = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found.")

    svc_name = ""
    if finding_in.port_id:
        pt = db.query(models.Port).filter(models.Port.id == finding_in.port_id).first()
        if pt:
            svc_name = pt.service

    calculated_score = finding_in.risk_score
    if calculated_score == 0.0:
        risk_res = RiskEngine.calculate_risk_score(
            severity=finding_in.severity,
            cvss_score=7.0,
            exposure_level="High",
            service_name=svc_name,
            confidence_score=finding_in.confidence
        )
        calculated_score = risk_res["final_risk_score"]

    target_obj = db.query(models.Target).filter(models.Target.id == finding_in.target_id).first()
    port_obj = db.query(models.Port).filter(models.Port.id == finding_in.port_id).first() if finding_in.port_id else None
    host_str = target_obj.host if target_obj else str(finding_in.target_id)
    port_num = port_obj.port if port_obj else 0
    fp = FindingEngine.generate_fingerprint(host_str, port_num, finding_in.rule_id or "MANUAL")

    f = models.Finding(
        project_id=project_id,
        target_id=finding_in.target_id,
        port_id=finding_in.port_id,
        rule_id=finding_in.rule_id,
        fingerprint=fp,
        title=finding_in.title,
        description=finding_in.description,
        severity=finding_in.severity,
        risk_score=calculated_score,
        confidence=finding_in.confidence,
        evidence=finding_in.evidence,
        impact=finding_in.impact,
        recommendation=finding_in.recommendation,
        source=finding_in.source,
        status=finding_in.status
    )
    db.add(f)
    db.commit()
    db.refresh(f)

    ActivityService.log_event(db, project_id, "finding_created", f"Finding created: {f.title}")

    out = FindingOut.from_orm(f)
    out.target_host = f.target.host if f.target else "N/A"
    out.project_name = proj.name
    return out

@router.get("/{finding_id}", response_model=FindingOut)
def get_finding(finding_id: int, db: Session = Depends(get_db)):
    f = db.query(models.Finding).filter(models.Finding.id == finding_id).first()
    if not f:
        raise HTTPException(status_code=404, detail="Finding not found.")
    out = FindingOut.from_orm(f)
    out.target_host = f.target.host if f.target else "192.168.56.10"
    out.project_name = f.project.name if f.project else "Default Project"
    out.port_number = f.port.port if f.port else None
    out.port_service = f.port.service if f.port else None
    out.cvss_score = round(f.risk_score / 10.0, 1)
    out.calculated_risk_score = f.risk_score
    return out

@router.get("/{finding_id}/risk-breakdown", response_model=RiskBreakdownOut)
def get_risk_breakdown(finding_id: int, db: Session = Depends(get_db)):
    f = db.query(models.Finding).filter(models.Finding.id == finding_id).first()
    if not f:
        raise HTTPException(status_code=404, detail="Finding not found.")

    svc_name = f.port.service if f.port else ""
    cvss = round(f.risk_score / 10.0, 1)
    
    risk_calc = RiskEngine.calculate_risk_score(
        severity=f.severity,
        cvss_score=cvss,
        exposure_level="High",
        service_name=svc_name,
        confidence_score=f.confidence
    )

    return RiskBreakdownOut(
        finding_id=f.id,
        severity=f.severity,
        severity_weight=risk_calc["severity_weight"],
        cvss_score=cvss,
        cvss_component=risk_calc["cvss_component"],
        exposure_level="High",
        exposure_weight=risk_calc["exposure_weight"],
        service_importance=risk_calc["service_importance"],
        confidence_score=risk_calc["confidence_score"],
        final_risk_score=f.risk_score,
        risk_level=risk_calc["risk_level"],
        formula_explanation=risk_calc["formula_explanation"],
        score_breakdown=risk_calc["score_breakdown"]
    )

@router.put("/{finding_id}", response_model=FindingOut)
def update_finding(finding_id: int, finding_in: FindingUpdate, db: Session = Depends(get_db)):
    f = db.query(models.Finding).filter(models.Finding.id == finding_id).first()
    if not f:
        raise HTTPException(status_code=404, detail="Finding not found.")

    update_data = finding_in.dict(exclude_unset=True)
    for field, val in update_data.items():
        setattr(f, field, val)

    db.commit()
    db.refresh(f)
    out = FindingOut.from_orm(f)
    out.target_host = f.target.host if f.target else "N/A"
    return out

@router.delete("/{finding_id}")
def delete_finding(finding_id: int, db: Session = Depends(get_db)):
    f = db.query(models.Finding).filter(models.Finding.id == finding_id).first()
    if not f:
        raise HTTPException(status_code=404, detail="Finding not found.")
    db.delete(f)
    db.commit()
    return {"status": "success", "message": f"Finding {finding_id} deleted."}
