from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from app.database.session import get_db
from app.database import models

router = APIRouter()

class FindingTechniqueCreate(BaseModel):
    technique_id: str # e.g. T1046
    confidence: Optional[str] = "High"
    mapping_source: Optional[str] = "manual"
    rationale: Optional[str] = None

@router.get("/mitre/techniques")
def get_mitre_techniques(db: Session = Depends(get_db)):
    techs = db.query(models.MITRETechnique).all()
    return [
        {
            "id": t.id,
            "technique_id": t.technique_id,
            "name": t.name,
            "tactic": t.tactic,
            "description": t.description,
            "url": t.url
        }
        for t in techs
    ]

@router.get("/mitre/techniques/{technique_id}")
def get_mitre_technique_detail(technique_id: str, db: Session = Depends(get_db)):
    t = db.query(models.MITRETechnique).filter(
        (models.MITRETechnique.technique_id == technique_id) | (models.MITRETechnique.id == (int(technique_id) if technique_id.isdigit() else -1))
    ).first()

    if not t:
        raise HTTPException(status_code=404, detail=f"MITRE Technique '{technique_id}' not found.")

    # Find related findings mapped to this technique
    fts = db.query(models.FindingTechnique).filter(models.FindingTechnique.technique_id == t.id).all()
    finding_ids = [ft.finding_id for ft in fts]
    findings = db.query(models.Finding).filter(models.Finding.id.in_(finding_ids)).all() if finding_ids else []

    target_ids = list(set(f.target_id for f in findings))
    targets = db.query(models.Target).filter(models.Target.id.in_(target_ids)).all() if target_ids else []

    return {
        "id": t.id,
        "technique_id": t.technique_id,
        "name": t.name,
        "tactic": t.tactic,
        "description": t.description,
        "url": t.url,
        "mapped_findings": [
            {
                "id": f.id,
                "title": f.title,
                "severity": f.severity,
                "target_host": f.target.host if f.target else "N/A"
            }
            for f in findings
        ],
        "mapped_targets": [t.host for t in targets],
        "disclaimer": "Relevant ATT&CK mapping — not proof that the technique was executed."
    }

@router.get("/projects/{project_id}/mitre")
def get_project_mitre_summary(project_id: int, db: Session = Depends(get_db)):
    findings = db.query(models.Finding).filter(models.Finding.project_id == project_id).all()
    finding_ids = [f.id for f in findings]

    if not finding_ids:
        return {
            "mapped_techniques": 0,
            "tactics_represented": 0,
            "findings_with_mappings": 0,
            "mappings": []
        }

    fts = db.query(models.FindingTechnique).filter(models.FindingTechnique.finding_id.in_(finding_ids)).all()

    tech_ids = list(set(ft.technique_id for ft in fts))
    techs = db.query(models.MITRETechnique).filter(models.MITRETechnique.id.in_(tech_ids)).all()
    tech_map = {t.id: t for t in techs}

    tactics = list(set(t.tactic for t in techs))
    findings_mapped = list(set(ft.finding_id for ft in fts))

    mappings_res = []
    for ft in fts:
        t_obj = tech_map.get(ft.technique_id)
        f_obj = next((f for f in findings if f.id == ft.finding_id), None)
        if t_obj and f_obj:
            mappings_res.append({
                "id": ft.id,
                "finding_id": f_obj.id,
                "finding_title": f_obj.title,
                "finding_severity": f_obj.severity,
                "technique_id": t_obj.technique_id,
                "technique_name": t_obj.name,
                "tactic": t_obj.tactic,
                "confidence": ft.confidence,
                "mapping_source": ft.mapping_source,
                "rationale": ft.rationale or "Relevant ATT&CK Technique mapping."
            })

    return {
        "mapped_techniques": len(techs),
        "tactics_represented": len(tactics),
        "findings_with_mappings": len(findings_mapped),
        "mappings": mappings_res
    }

@router.get("/findings/{finding_id}/mitre")
def get_finding_mitre_mappings(finding_id: int, db: Session = Depends(get_db)):
    fts = db.query(models.FindingTechnique).filter(models.FindingTechnique.finding_id == finding_id).all()
    res = []
    for ft in fts:
        t_obj = ft.technique
        if t_obj:
            res.append({
                "id": ft.id,
                "technique_id": t_obj.technique_id,
                "name": t_obj.name,
                "tactic": t_obj.tactic,
                "confidence": ft.confidence,
                "mapping_source": ft.mapping_source,
                "rationale": ft.rationale,
                "url": t_obj.url
            })
    return res

@router.post("/findings/{finding_id}/mitre")
def add_finding_mitre_mapping(finding_id: int, req: FindingTechniqueCreate, db: Session = Depends(get_db)):
    finding = db.query(models.Finding).filter(models.Finding.id == finding_id).first()
    if not finding:
        raise HTTPException(status_code=404, detail="Finding not found.")

    tech = db.query(models.MITRETechnique).filter(models.MITRETechnique.technique_id == req.technique_id).first()
    if not tech:
        raise HTTPException(status_code=404, detail=f"MITRE Technique '{req.technique_id}' not found.")

    existing = db.query(models.FindingTechnique).filter(
        models.FindingTechnique.finding_id == finding_id,
        models.FindingTechnique.technique_id == tech.id
    ).first()

    if existing:
        return {"status": "exists", "message": f"Mapping already exists for {req.technique_id}."}

    new_map = models.FindingTechnique(
        finding_id=finding_id,
        technique_id=tech.id,
        mapping_source=req.mapping_source or "manual",
        confidence=req.confidence or "High",
        rationale=req.rationale or f"Relevant ATT&CK Technique — {tech.name} mapped to finding."
    )
    db.add(new_map)
    db.commit()
    db.refresh(new_map)

    return {"status": "success", "id": new_map.id, "technique_id": tech.technique_id}

@router.delete("/findings/{finding_id}/mitre/{mapping_id}")
def delete_finding_mitre_mapping(finding_id: int, mapping_id: int, db: Session = Depends(get_db)):
    ft = db.query(models.FindingTechnique).filter(
        models.FindingTechnique.id == mapping_id,
        models.FindingTechnique.finding_id == finding_id
    ).first()

    if not ft:
        raise HTTPException(status_code=404, detail="Mapping not found.")

    db.delete(ft)
    db.commit()
    return {"status": "success", "message": f"Mapping #{mapping_id} deleted."}
