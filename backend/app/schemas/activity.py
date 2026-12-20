from pydantic import BaseModel
from datetime import datetime

class ActivityLogOut(BaseModel):
    id: int
    project_id: int
    event_type: str
    description: str
    created_at: datetime

    class Config:
        from_attributes = True
