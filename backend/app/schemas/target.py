from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class TargetBase(BaseModel):
    host: str
    target_type: str = "Server" # Server, Workstation, Router, Database
    description: Optional[str] = None
    authorized: bool = True
    notes: Optional[str] = None

class TargetCreate(TargetBase):
    project_id: Optional[int] = None

class TargetUpdate(BaseModel):
    host: Optional[str] = None
    target_type: Optional[str] = None
    description: Optional[str] = None
    authorized: Optional[bool] = None
    notes: Optional[str] = None

class TargetOut(TargetBase):
    id: int
    project_id: int
    created_at: datetime
    port_count: Optional[int] = 0
    service_count: Optional[int] = 0
    finding_count: Optional[int] = 0
    risk_score: Optional[float] = 0.0
    ip_address: Optional[str] = None
    hostname: Optional[str] = None
    data_classification: Optional[str] = "LIVE_AUTHORIZED"

    class Config:
        from_attributes = True

class PortOut(BaseModel):
    id: int
    scan_id: Optional[int] = None
    target_id: int
    port: int
    protocol: str
    state: str
    service: str
    product: Optional[str] = None
    version: Optional[str] = None
    created_at: datetime
    service_name: Optional[str] = None

    class Config:
        from_attributes = True
