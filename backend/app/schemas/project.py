from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ProjectBase(BaseModel):
    name: str
    description: Optional[str] = None
    authorized_lab: bool = True
    status: str = "Active"

class ProjectCreate(ProjectBase):
    pass

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    authorized_lab: Optional[bool] = None
    status: Optional[str] = None

class ProjectOut(ProjectBase):
    id: int
    created_at: datetime
    updated_at: datetime
    target_count: Optional[int] = 0
    scan_count: Optional[int] = 0
    finding_count: Optional[int] = 0
    risk_level: Optional[str] = "Low"

    class Config:
        from_attributes = True
