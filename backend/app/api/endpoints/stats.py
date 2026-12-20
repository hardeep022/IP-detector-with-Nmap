from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.database import models

router = APIRouter()

@router.get("", summary="Get system stats summary")
@router.get("/", summary="Get system stats summary (slash)")
@router.get("/summary", summary="Get system stats summary (legacy alias)")
def get_dashboard_summary(db: Session = Depends(get_db)):
    total_projects = db.query(models.Project).count()
    total_targets = db.query(models.Target).count()
    total_scans = db.query(models.Scan).count()
    total_services = db.query(models.Service).count()
    open_ports = db.query(models.Service).filter(models.Service.state == "open").count()
    
    findings = db.query(models.Finding).all()
    total_findings = len(findings)
    
    critical_count = sum(1 for f in findings if f.severity.upper() == "CRITICAL")
    high_count = sum(1 for f in findings if f.severity.upper() == "HIGH")
    medium_count = sum(1 for f in findings if f.severity.upper() == "MEDIUM")
    low_count = sum(1 for f in findings if f.severity.upper() == "LOW")
    info_count = sum(1 for f in findings if f.severity.upper() == "INFO")

    recent_scans = db.query(models.Scan).order_by(models.Scan.started_at.desc()).limit(5).all()
    recent_findings = db.query(models.Finding).order_by(models.Finding.created_at.desc()).limit(5).all()

    recent_scans_data = []
    for s in recent_scans:
        recent_scans_data.append({
            "id": s.id,
            "target_ip": s.target.host if s.target else "N/A",
            "scan_type": s.scan_type,
            "status": s.status,
            "executed_at": s.started_at
        })

    recent_findings_data = []
    for f in recent_findings:
        recent_findings_data.append({
            "id": f.id,
            "title": f.title,
            "severity": f.severity,
            "target_ip": f.target.host if f.target else "N/A",
            "risk_score": f.risk_score,
            "created_at": f.created_at
        })

    return {
        "total_projects": total_projects,
        "total_targets": total_targets,
        "total_scans": total_scans,
        "total_services": total_services,
        "open_ports": open_ports,
        "total_findings": total_findings,
        "severity_counts": {
            "critical": critical_count,
            "high": high_count,
            "medium": medium_count,
            "low": low_count,
            "info": info_count
        },
        "recent_scans": recent_scans_data,
        "recent_findings": recent_findings_data
    }
