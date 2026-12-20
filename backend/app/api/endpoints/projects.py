from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database.session import get_db
from app.database import models
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectOut
from app.schemas.activity import ActivityLogOut
from app.services.activity_service import ActivityService

router = APIRouter()

@router.get("", response_model=List[ProjectOut])
@router.get("/", response_model=List[ProjectOut])
def get_projects(db: Session = Depends(get_db)):
    projects = db.query(models.Project).all()
    res = []
    for p in projects:
        t_count = db.query(models.Target).filter(models.Target.project_id == p.id).count()
        s_count = db.query(models.Scan).filter(models.Scan.project_id == p.id).count()
        f_count = db.query(models.Finding).filter(models.Finding.project_id == p.id).count()
        
        crit_count = db.query(models.Finding).filter(models.Finding.project_id == p.id, models.Finding.severity.ilike("Critical")).count()
        high_count = db.query(models.Finding).filter(models.Finding.project_id == p.id, models.Finding.severity.ilike("High")).count()
        risk_level = "Critical" if crit_count > 0 else "High" if high_count > 0 else "Medium" if f_count > 0 else "Low"

        out = ProjectOut.from_orm(p)
        out.target_count = t_count
        out.scan_count = s_count
        out.finding_count = f_count
        out.risk_level = risk_level
        res.append(out)
    return res

@router.post("", response_model=ProjectOut)
@router.post("/", response_model=ProjectOut)
def create_project(project_in: ProjectCreate, db: Session = Depends(get_db)):
    if not project_in.authorized_lab:
        raise HTTPException(
            status_code=400,
            detail="RedOps AI is restricted to authorized laboratory environments. 'authorized_lab' must be True."
        )
    p = models.Project(**project_in.dict())
    db.add(p)
    db.commit()
    db.refresh(p)
    
    ActivityService.log_event(db, p.id, "project_created", f"Project created: {p.name}")

    out = ProjectOut.from_orm(p)
    out.target_count = 0
    out.scan_count = 0
    out.finding_count = 0
    out.risk_level = "Low"
    return out

@router.get("/{project_id}", response_model=ProjectOut)
def get_project(project_id: int, db: Session = Depends(get_db)):
    p = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Project not found.")
    
    t_count = db.query(models.Target).filter(models.Target.project_id == p.id).count()
    s_count = db.query(models.Scan).filter(models.Scan.project_id == p.id).count()
    f_count = db.query(models.Finding).filter(models.Finding.project_id == p.id).count()
    
    crit_count = db.query(models.Finding).filter(models.Finding.project_id == p.id, models.Finding.severity.ilike("Critical")).count()
    high_count = db.query(models.Finding).filter(models.Finding.project_id == p.id, models.Finding.severity.ilike("High")).count()
    risk_level = "Critical" if crit_count > 0 else "High" if high_count > 0 else "Medium" if f_count > 0 else "Low"

    out = ProjectOut.from_orm(p)
    out.target_count = t_count
    out.scan_count = s_count
    out.finding_count = f_count
    out.risk_level = risk_level
    return out

@router.put("/{project_id}", response_model=ProjectOut)
def update_project(project_id: int, project_in: ProjectUpdate, db: Session = Depends(get_db)):
    p = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Project not found.")
    
    update_data = project_in.dict(exclude_unset=True)
    for field, val in update_data.items():
        setattr(p, field, val)
        
    db.commit()
    db.refresh(p)
    
    out = ProjectOut.from_orm(p)
    return out

@router.delete("/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db)):
    p = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Project not found.")
    db.delete(p)
    db.commit()
    return {"status": "success", "message": f"Project {project_id} deleted successfully."}

@router.get("/{project_id}/dashboard")
def get_project_dashboard(project_id: int, db: Session = Depends(get_db)):
    p = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not p:
        p = db.query(models.Project).first()
        if not p:
            raise HTTPException(status_code=404, detail="No active security project found.")
        project_id = p.id

    targets = db.query(models.Target).filter(models.Target.project_id == project_id).all()
    target_ids = [t.id for t in targets]
    
    total_targets = len(targets)
    all_scans = db.query(models.Scan).filter(models.Scan.project_id == project_id).all()
    total_scans = len(all_scans)
    successful_scans = sum(1 for s in all_scans if s.status.upper() == "COMPLETED")
    failed_scans = sum(1 for s in all_scans if s.status.upper() == "FAILED")

    total_ports = db.query(models.Port).filter(models.Port.target_id.in_(target_ids)).count() if target_ids else 0
    open_ports = db.query(models.Port).filter(models.Port.target_id.in_(target_ids), models.Port.state == "open").count() if target_ids else 0

    findings = db.query(models.Finding).filter(models.Finding.project_id == project_id).all()
    total_findings = len(findings)
    
    crit_count = sum(1 for f in findings if f.severity.upper() == "CRITICAL")
    high_count = sum(1 for f in findings if f.severity.upper() == "HIGH")
    med_count = sum(1 for f in findings if f.severity.upper() == "MEDIUM")
    low_count = sum(1 for f in findings if f.severity.upper() == "LOW")

    # Recent scans telemetry
    recent_scans = db.query(models.Scan).filter(models.Scan.project_id == project_id).order_by(models.Scan.started_at.desc()).limit(5).all()
    recent_scans_data = []
    for s in recent_scans:
        p_count = db.query(models.Port).filter(models.Port.scan_id == s.id).count()
        recent_scans_data.append({
            "id": s.id,
            "target_ip": s.target.host if s.target else "N/A",
            "target_name": s.target.description if s.target else "Lab Target",
            "scan_type": s.scan_type,
            "status": s.status,
            "open_ports": p_count,
            "duration": f"{s.duration_seconds or 8}s",
            "executed_at": s.started_at
        })

    # Recent findings
    recent_findings = db.query(models.Finding).filter(models.Finding.project_id == project_id).order_by(models.Finding.created_at.desc()).limit(5).all()
    recent_findings_data = []
    for f in recent_findings:
        recent_findings_data.append({
            "id": f.id,
            "title": f.title,
            "severity": f.severity,
            "target_ip": f.target.host if f.target else "N/A",
            "risk_score": f.risk_score,
            "source": f.source,
            "created_at": f.created_at
        })

    # Risk distribution
    risk_dist = [
        {"name": "Critical", "value": crit_count, "color": "#ef4444"},
        {"name": "High", "value": high_count, "color": "#f97316"},
        {"name": "Medium", "value": med_count, "color": "#eab308"},
        {"name": "Low", "value": low_count, "color": "#3b82f6"}
    ]

    # Top exposed services
    top_services_raw = db.query(models.Port.service, models.Port.port).filter(models.Port.target_id.in_(target_ids)).all() if target_ids else []
    service_counter = {}
    for svc, prt in top_services_raw:
        label = f"{svc.upper()} ({prt})"
        service_counter[label] = service_counter.get(label, 0) + 1
    
    top_exposed_services = [{"service": k, "count": v} for k, v in sorted(service_counter.items(), key=lambda x: x[1], reverse=True)[:5]]

    # Recent activity logs
    activities = db.query(models.ActivityLog).filter(models.ActivityLog.project_id == project_id).order_by(models.ActivityLog.created_at.desc()).limit(8).all()
    activity_data = [ActivityLogOut.from_orm(a) for a in activities]

    return {
        "project_id": p.id,
        "project_name": p.name,
        "authorized_lab": p.authorized_lab,
        "total_targets": total_targets,
        "total_scans": total_scans,
        "successful_scans": successful_scans,
        "failed_scans": failed_scans,
        "total_ports": total_ports,
        "open_ports": open_ports,
        "total_findings": total_findings,
        "critical_findings": crit_count,
        "high_findings": high_count,
        "medium_findings": med_count,
        "low_findings": low_count,
        "recent_scans": recent_scans_data,
        "recent_findings": recent_findings_data,
        "risk_distribution": risk_dist,
        "top_exposed_services": top_exposed_services,
        "recent_activities": activity_data
    }
