from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services.seed_data import reset_demo_data

router = APIRouter()

@router.post("/reset")
def reset_demo_dataset(db: Session = Depends(get_db)):
    result = reset_demo_data(db)
    return result


