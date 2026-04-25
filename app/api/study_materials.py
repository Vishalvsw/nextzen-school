from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import StudyMaterial
from app.schemas import StudyMaterialCreate, StudyMaterialResponse
from app.api.auth import get_current_admin
import random
import string

router = APIRouter()

def generate_material_id():
    return f"MAT{''.join(random.choices(string.digits, k=6))}"

@router.post("/materials", response_model=StudyMaterialResponse)
def create_material(
    material: StudyMaterialCreate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    db_material = StudyMaterial(
        material_id=generate_material_id(),
        uploaded_by=current_admin.id,
        **material.dict()
    )
    db.add(db_material)
    db.commit()
    db.refresh(db_material)
    return db_material

@router.get("/materials", response_model=List[StudyMaterialResponse])
def get_materials(
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    return db.query(StudyMaterial).all()
