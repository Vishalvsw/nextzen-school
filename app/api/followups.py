from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import StudentFollowUp
from app.schemas import StudentFollowUpCreate, StudentFollowUpResponse
from app.api.auth import get_current_admin

router = APIRouter()

@router.post("/followups", response_model=StudentFollowUpResponse)
def create_followup(
    followup: StudentFollowUpCreate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    db_followup = StudentFollowUp(
        follow_up_by=current_admin.id,
        **followup.dict()
    )
    db.add(db_followup)
    db.commit()
    db.refresh(db_followup)
    return db_followup

@router.get("/followups", response_model=List[StudentFollowUpResponse])
def get_followups(
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    return db.query(StudentFollowUp).all()
