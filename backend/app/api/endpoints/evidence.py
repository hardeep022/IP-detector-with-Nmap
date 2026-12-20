from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database.session import get_db
from app.database import models
from app.schemas.evidence import EvidenceCreate, EvidenceOut

router = APIRouter()

@router.get("/", response_model=List[EvidenceOut])
def get_evidences(
    project_id: Optional[int] = Query(None),
    target_id: Optional[int] = Query(None),
    finding_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(models.Evidence)

    # Join models.Finding if filtering by project_id or target_id
    if project_id or target_id:
        query = query.join(models.Finding, models.Evidence.finding_id == models.Finding.id)
        if project_id:
            query = query.filter(models.Finding.project_id == project_id)
        if target_id:
            query = query.filter(models.Finding.target_id == target_id)

    if finding_id:
        query = query.filter(models.Evidence.finding_id == finding_id)

    return [EvidenceOut.from_orm(e) for e in query.all()]

@router.post("/", response_model=EvidenceOut)
def create_evidence(evidence_in: EvidenceCreate, db: Session = Depends(get_db)):
    e = models.Evidence(**evidence_in.dict())
    db.add(e)
    db.commit()
    db.refresh(e)
    return EvidenceOut.from_orm(e)

@router.delete("/{evidence_id}")
def delete_evidence(evidence_id: int, db: Session = Depends(get_db)):
    e = db.query(models.Evidence).filter(models.Evidence.id == evidence_id).first()
    if not e:
        raise HTTPException(status_code=404, detail="Evidence item not found.")
    db.delete(e)
    db.commit()
    return {"status": "success", "message": f"Evidence {evidence_id} deleted."}
