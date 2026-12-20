from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class EvidenceBase(BaseModel):
    finding_id: Optional[int] = None
    evidence_type: str = "text" # text, scan_log, screenshot_ref
    content: str
    filename: Optional[str] = None

class EvidenceCreate(EvidenceBase):
    pass

class EvidenceOut(EvidenceBase):
    id: int
    created_at: datetime
    title: Optional[str] = None
    data: Optional[str] = None

    class Config:
        from_attributes = True
