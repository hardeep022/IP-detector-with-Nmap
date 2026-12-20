from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Body
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timezone
from app.database.session import get_db
from app.database import models
from app.schemas.scan import ScanCreateReq, ScanOut, NmapXMLImportReq
from app.schemas.target import PortOut
from app.services.nmap_service import NmapService
from app.services.risk_engine import RiskEngine
from app.services.activity_service import ActivityService

router = APIRouter()

@router.get("", response_model=List[ScanOut])
@router.get("/", response_model=List[ScanOut])
def get_all_scans(
    project_id: Optional[int] = Query(None),
    target_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(models.Scan)
    if project_id:
        query = query.filter(models.Scan.project_id == project_id)
    if target_id:
        query = query.filter(models.Scan.target_id == target_id)
    
    scans = query.order_by(models.Scan.started_at.desc()).all()
    res = []
    for s in scans:
        out = ScanOut.from_orm(s)
        out.target_host = s.target.host if s.target else "N/A"
        res.append(out)
    return res

@router.get("/project/{project_id}", response_model=List[ScanOut])
def get_project_scans(project_id: int, db: Session = Depends(get_db)):
    scans = db.query(models.Scan).filter(models.Scan.project_id == project_id).order_by(models.Scan.started_at.desc()).all()
    res = []
    for s in scans:
        out = ScanOut.from_orm(s)
        out.target_host = s.target.host if s.target else "N/A"
        res.append(out)
    return res

@router.post("/project/{project_id}", response_model=ScanOut)
def create_and_run_project_scan(project_id: int, scan_req: ScanCreateReq, db: Session = Depends(get_db)):
    proj = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found.")

    target = db.query(models.Target).filter(models.Target.id == scan_req.target_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="Target host not found.")

    if not target.authorized:
        raise HTTPException(
            status_code=400,
            detail="Scanning is disabled until this target is explicitly confirmed as an authorized lab target."
        )

    scan_profile = scan_req.scan_type or "BASIC"

    try:
        scan = NmapService.execute_and_persist_scan(db, target.id, scan_profile)
        out = ScanOut.from_orm(scan)
        out.target_host = target.host
        return out
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{scan_id}", response_model=ScanOut)
def get_scan(scan_id: int, db: Session = Depends(get_db)):
    s = db.query(models.Scan).filter(models.Scan.id == scan_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Scan record not found.")
    out = ScanOut.from_orm(s)
    out.target_host = s.target.host if s.target else "N/A"
    return out

@router.get("/{scan_id}/ports", response_model=List[PortOut])
def get_scan_ports(scan_id: int, db: Session = Depends(get_db)):
    ports = db.query(models.Port).filter(models.Port.scan_id == scan_id).all()
    res = []
    for p in ports:
        out = PortOut.from_orm(p)
        out.service_name = p.service
        res.append(out)
    return res

@router.post("/import-nmap", response_model=ScanOut)
def import_nmap_xml(import_req: NmapXMLImportReq, db: Session = Depends(get_db)):
    if not import_req.lab_environment_confirmed:
        raise HTTPException(
            status_code=400,
            detail="Scan ingestion requires explicit confirmation that target belongs to an authorized lab environment."
        )
    
    target = db.query(models.Target).filter(models.Target.id == import_req.target_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="Target host not found.")

    try:
        parsed_hosts = NmapService.parse_nmap_xml(import_req.xml_content)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"XML Parsing Error: {str(e)}")

    if not parsed_hosts:
        raise HTTPException(status_code=400, detail="Empty XML scan payload or no active hosts found.")

    scan = models.Scan(
        project_id=target.project_id,
        target_id=target.id,
        scan_type="IMPORTED_XML",
        status="Completed",
        started_at=datetime.now(timezone.utc).replace(tzinfo=None),
        completed_at=datetime.now(timezone.utc).replace(tzinfo=None),
        duration_seconds=1,
        raw_output=import_req.xml_content[:10000]
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)

    for host_data in parsed_hosts:
        for svc in host_data["services"]:
            port_model = models.Port(
                scan_id=scan.id,
                target_id=target.id,
                port=svc["port"],
                protocol=svc["protocol"],
                state=svc["state"],
                service=svc["service_name"],
                product=svc["product"],
                version=svc["version"]
            )
            db.add(port_model)
            db.commit()
            db.refresh(port_model)

            ActivityService.log_event(db, target.project_id, "service_discovered", f"Discovered service: {svc['service_name'].upper()} on {target.host}:{svc['port']}")

            for f in host_data["findings"]:
                if f["affected_port"] == svc["port"]:
                    risk_res = RiskEngine.calculate_risk_score(
                        severity=f["severity"],
                        cvss_score=f["cvss_score"],
                        exposure_level="High",
                        service_name=svc["service_name"],
                        confidence_score=95.0
                    )
                    finding_model = models.Finding(
                        project_id=target.project_id,
                        target_id=target.id,
                        port_id=port_model.id,
                        title=f["title"],
                        description=f["description"],
                        severity=f["severity"],
                        risk_score=risk_res["final_risk_score"],
                        confidence=95.0,
                        evidence=f["evidence"],
                        impact="Potential service disruption or command execution.",
                        recommendation=f["recommendation"],
                        source="Nmap XML Scanner",
                        status="Open"
                    )
                    db.add(finding_model)
                    db.commit()
                    ActivityService.log_event(db, target.project_id, "finding_created", f"Finding created: {f['title']} on {target.host}")

    ActivityService.log_event(db, target.project_id, "scan_imported", f"Scan imported: Nmap XML results ingested for {target.host}")

    out = ScanOut.from_orm(scan)
    out.target_host = target.host
    return out
