import os
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database.session import get_db
from app.database import models
from app.schemas.report import ReportCreate, ReportResponse, ReportSummaryResponse
from app.services.report_service import ReportService, mask_secrets

router = APIRouter()


@router.get("/projects/{project_id}/reports", response_model=List[ReportSummaryResponse])
def list_project_reports(project_id: int, db: Session = Depends(get_db)):
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")

    reports = (
        db.query(models.Report)
        .filter(models.Report.project_id == project_id)
        .order_by(desc(models.Report.created_at))
        .all()
    )

    res = []
    for r in reports:
        res.append(
            ReportSummaryResponse(
                id=r.id,
                project_id=r.project_id,
                project_name=project.name,
                name=r.name,
                format=r.format,
                status=r.status,
                created_at=r.created_at,
                finding_count=r.finding_count,
                overall_risk=r.overall_risk,
            )
        )
    return res


@router.post("/projects/{project_id}/reports", response_model=ReportResponse)
def create_project_report(project_id: int, req: ReportCreate, db: Session = Depends(get_db)):
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")

    findings = db.query(models.Finding).filter(models.Finding.project_id == project_id).all()
    finding_count = len(findings)
    overall_risk = round(sum(f.risk_score for f in findings) / max(finding_count, 1), 1) if findings else 0.0

    report = models.Report(
        project_id=project_id,
        name=req.name,
        format=req.format or "BOTH",
        status="Completed",
        summary=f"Professional penetration testing report for {project.name}.",
        finding_count=finding_count,
        overall_risk=overall_risk,
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return report


@router.get("/reports/{report_id}", response_model=ReportResponse)
def get_report_detail(report_id: int, db: Session = Depends(get_db)):
    report = db.query(models.Report).filter(models.Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found.")
    return report


@router.get("/reports/{report_id}/html", response_class=Response)
def get_report_html(report_id: int, db: Session = Depends(get_db)):
    report = db.query(models.Report).filter(models.Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found.")

    html_content = ReportService.generate_html_report(report.project_id, db)
    return Response(
        content=html_content,
        media_type="text/html",
        headers={"Content-Disposition": f'inline; filename="RedOps_Report_{report.id}.html"'}
    )


@router.get("/reports/{report_id}/pdf", response_class=Response)
def get_report_pdf(report_id: int, db: Session = Depends(get_db)):
    report = db.query(models.Report).filter(models.Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found.")

    pdf_bytes = ReportService.generate_pdf_report(report.project_id, db)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="RedOps_Report_{report.id}.pdf"'}
    )


@router.delete("/reports/{report_id}")
def delete_report(report_id: int, db: Session = Depends(get_db)):
    report = db.query(models.Report).filter(models.Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found.")

    db.delete(report)
    db.commit()
    return {"message": "Report deleted successfully."}


# Legacy direct project html route
@router.get("/project/{project_id}/html", response_class=Response)
def get_project_report_html_legacy(project_id: int, db: Session = Depends(get_db)):
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")

    html_content = ReportService.generate_html_report(project_id, db)
    return Response(content=html_content, media_type="text/html")
