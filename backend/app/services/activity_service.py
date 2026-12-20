from sqlalchemy.orm import Session
from app.database.models import ActivityLog

class ActivityService:
    @staticmethod
    def log_event(db: Session, project_id: int, event_type: str, description: str):
        try:
            log = ActivityLog(
                project_id=project_id,
                event_type=event_type,
                description=description
            )
            db.add(log)
            db.commit()
            return log
        except Exception as e:
            db.rollback()
            print(f"[ActivityLog Error] Failed to log event: {str(e)}")
            return None
