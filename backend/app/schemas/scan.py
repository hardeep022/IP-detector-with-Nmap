from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ScanCreateReq(BaseModel):
    target_id: int
    lab_environment_confirmed: bool
    scan_type: Optional[str] = "BASIC" # BASIC, SERVICE, IMPORTED_XML
    scan_arguments: Optional[str] = "-sV -F"

class ScanOut(BaseModel):
    id: int
    project_id: int
    target_id: int
    scan_type: str
    status: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    duration_seconds: Optional[int] = 0
    raw_output: Optional[str] = None
    error_message: Optional[str] = None
    target_host: Optional[str] = None
    open_ports: Optional[int] = 0
    discovered_port_count: Optional[int] = 0
    scan_profile: Optional[str] = None
    scan_duration: Optional[int] = 0

    class Config:
        from_attributes = True

class NmapXMLImportReq(BaseModel):
    target_id: int
    lab_environment_confirmed: bool
    xml_content: str
