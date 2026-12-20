from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database.session import get_db
from app.database import models
from app.schemas.target import TargetCreate, TargetUpdate, TargetOut, PortOut
from app.schemas.scan import ScanOut
from app.services.activity_service import ActivityService

router = APIRouter()

@router.get("", response_model=List[TargetOut])
@router.get("/", response_model=List[TargetOut])
def get_all_targets(project_id: Optional[int] = Query(None), db: Session = Depends(get_db)):
    query = db.query(models.Target)
    if project_id:
        query = query.filter(models.Target.project_id == project_id)
    targets = query.all()
    res = []
    for t in targets:
        p_count = db.query(models.Port).filter(models.Port.target_id == t.id).count()
        f_count = db.query(models.Finding).filter(models.Finding.target_id == t.id).count()
        max_risk = db.query(models.Finding.risk_score).filter(models.Finding.target_id == t.id).order_by(models.Finding.risk_score.desc()).first()
        t_risk = max_risk[0] if max_risk else 0.0

        out = TargetOut.from_orm(t)
        out.port_count = p_count
        out.service_count = p_count
        out.finding_count = f_count
        out.risk_score = t_risk
        out.ip_address = t.host
        out.hostname = t.host
        res.append(out)
    return res

@router.get("/project/{project_id}", response_model=List[TargetOut])
def get_project_targets(project_id: int, db: Session = Depends(get_db)):
    targets = db.query(models.Target).filter(models.Target.project_id == project_id).all()
    res = []
    for t in targets:
        p_count = db.query(models.Port).filter(models.Port.target_id == t.id).count()
        f_count = db.query(models.Finding).filter(models.Finding.target_id == t.id).count()
        max_risk = db.query(models.Finding.risk_score).filter(models.Finding.target_id == t.id).order_by(models.Finding.risk_score.desc()).first()
        t_risk = max_risk[0] if max_risk else 0.0

        out = TargetOut.from_orm(t)
        out.port_count = p_count
        out.service_count = p_count
        out.finding_count = f_count
        out.risk_score = t_risk
        out.ip_address = t.host
        out.hostname = t.host
        res.append(out)
    return res

@router.post("/project/{project_id}", response_model=TargetOut)
def create_project_target(project_id: int, target_in: TargetCreate, db: Session = Depends(get_db)):
    proj = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Parent Project not found.")

    if not target_in.authorized:
        raise HTTPException(
            status_code=400,
            detail="Target authorization flag MUST be explicitly confirmed before adding to lab scope."
        )

    t = models.Target(
        project_id=project_id,
        host=target_in.host,
        target_type=target_in.target_type,
        description=target_in.description,
        authorized=target_in.authorized,
        notes=target_in.notes
    )
    db.add(t)
    db.commit()
    db.refresh(t)

    ActivityService.log_event(db, project_id, "target_added", f"New target added: {t.host} ({t.target_type})")

    out = TargetOut.from_orm(t)
    out.port_count = 0
    out.service_count = 0
    out.finding_count = 0
    out.risk_score = 0.0
    out.ip_address = t.host
    out.hostname = t.host
    return out

@router.get("/{target_id}", response_model=TargetOut)
def get_target(target_id: int, db: Session = Depends(get_db)):
    t = db.query(models.Target).filter(models.Target.id == target_id).first()
    if not t:
        raise HTTPException(status_code=404, detail="Target host not found.")
    
    p_count = db.query(models.Port).filter(models.Port.target_id == t.id).count()
    f_count = db.query(models.Finding).filter(models.Finding.target_id == t.id).count()
    max_risk = db.query(models.Finding.risk_score).filter(models.Finding.target_id == t.id).order_by(models.Finding.risk_score.desc()).first()
    t_risk = max_risk[0] if max_risk else 0.0

    out = TargetOut.from_orm(t)
    out.port_count = p_count
    out.service_count = p_count
    out.finding_count = f_count
    out.risk_score = t_risk
    out.ip_address = t.host
    out.hostname = t.host
    return out

@router.get("/{target_id}/ports", response_model=List[PortOut])
def get_target_ports(target_id: int, db: Session = Depends(get_db)):
    ports = db.query(models.Port).filter(models.Port.target_id == target_id).all()
    res = []
    for p in ports:
        out = PortOut.from_orm(p)
        out.service_name = p.service
        res.append(out)
    return res

@router.get("/{target_id}/scans", response_model=List[ScanOut])
def get_target_scans(target_id: int, db: Session = Depends(get_db)):
    scans = db.query(models.Scan).filter(models.Scan.target_id == target_id).order_by(models.Scan.started_at.desc()).all()
    res = []
    for s in scans:
        out = ScanOut.from_orm(s)
        out.target_host = s.target.host if s.target else "N/A"
        res.append(out)
    return res

@router.put("/{target_id}", response_model=TargetOut)
def update_target(target_id: int, target_in: TargetUpdate, db: Session = Depends(get_db)):
    t = db.query(models.Target).filter(models.Target.id == target_id).first()
    if not t:
        raise HTTPException(status_code=404, detail="Target not found.")

    update_data = target_in.dict(exclude_unset=True)
    for field, val in update_data.items():
        setattr(t, field, val)

    db.commit()
    db.refresh(t)

    out = TargetOut.from_orm(t)
    out.ip_address = t.host
    out.hostname = t.host
    return out

@router.delete("/{target_id}")
def delete_target(target_id: int, db: Session = Depends(get_db)):
    t = db.query(models.Target).filter(models.Target.id == target_id).first()
    if not t:
        raise HTTPException(status_code=404, detail="Target not found.")
    db.delete(t)
    db.commit()
    return {"status": "success", "message": f"Target {target_id} deleted successfully."}
