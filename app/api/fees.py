from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import FeePayment, Student
from app.schemas import FeePaymentCreate, FeePaymentResponse
from app.api.auth import get_current_admin
import random
import string

router = APIRouter()

def generate_receipt_number():
    prefix = "RC"
    random_digits = ''.join(random.choices(string.digits, k=8))
    return f"{prefix}{random_digits}"

@router.post("/", response_model=FeePaymentResponse)
def create_fee_payment(
    fee: FeePaymentCreate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    student = db.query(Student).filter(Student.id == fee.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    db_fee = FeePayment(
        receipt_number=generate_receipt_number(),
        **fee.model_dump()
    )
    db.add(db_fee)
    db.commit()
    db.refresh(db_fee)
    return db_fee

@router.get("/", response_model=List[FeePaymentResponse])
def get_fee_payments(
    student_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    query = db.query(FeePayment)
    if student_id:
        query = query.filter(FeePayment.student_id == student_id)
    payments = query.all()
    return payments

@router.get("/student/{student_id}/summary")
def get_student_fee_summary(
    student_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    payments = db.query(FeePayment).filter(FeePayment.student_id == student_id).all()
    total_paid = sum(payment.amount for payment in payments)
    
    return {
        "student_id": student_id,
        "total_paid": total_paid,
        "payment_count": len(payments),
        "payments": payments
    }
