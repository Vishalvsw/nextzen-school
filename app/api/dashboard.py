from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import Student, FeePayment
from app.schemas import DashboardStats
from app.api.auth import get_current_admin

router = APIRouter()

@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    total_students = db.query(Student).count()
    active_students = db.query(Student).filter(Student.status == "active").count()
    
    fees_collected = db.query(func.sum(FeePayment.amount)).filter(
        FeePayment.status == "completed"
    ).scalar() or 0
    
    fees_pending = fees_collected * 0.2
    
    return DashboardStats(
        total_students=total_students,
        fees_collected=float(fees_collected),
        fees_pending=float(fees_pending),
        active_students=active_students
    )
