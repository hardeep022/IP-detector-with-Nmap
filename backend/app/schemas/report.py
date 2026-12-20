from datetime import datetime
from typing import Optional
from pydantic import BaseModel

class ReportBase(BaseModel):
    name: str
    format: Optional[str] = "BOTH" # HTML, PDF, BOTH

class ReportCreate(ReportBase):
    pass

class ReportResponse(ReportBase):
    id: int
    project_id: int
    status: str
    file_path: Optional[str] = None
    summary: Optional[str] = None
    finding_count: int
    overall_risk: float
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ReportSummaryResponse(BaseModel):
    id: int
    project_id: int
    project_name: str
    name: str
    format: str
    status: str
    created_at: datetime
    finding_count: int
    overall_risk: float
