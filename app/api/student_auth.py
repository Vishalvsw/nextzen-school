from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from jose import JWTError, jwt
from app.database import get_db
from app.models import Student, StudyMaterial, MaterialDistribution
import os

router = APIRouter()
security = HTTPBearer()

SECRET_KEY = "your-super-secret-key-2024"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 480

# Define request model
class StudentLoginRequest(BaseModel):
    username: str
    password: str

def create_student_token(student_id: int):
    """Create JWT token for student"""
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode = {"sub": str(student_id), "type": "student", "exp": expire}
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_student(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    """Verify student token and return student object"""
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        student_id = int(payload.get("sub"))
        if payload.get("type") != "student":
            raise HTTPException(status_code=401, detail="Invalid token type")
    except JWTError as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(e)}")
    
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=401, detail="Student not found")
    return student

@router.post("/student/login")
def student_login(request: StudentLoginRequest, db: Session = Depends(get_db)):
    """
    Student login endpoint
    Username can be: student_id, roll_number, or email
    Password: For demo, use 'student123' or roll_number
    """
    print(f"Student login attempt: username={request.username}")
    
    # Try to find student by different fields
    student = db.query(Student).filter(
        (Student.student_id == request.username) | 
        (Student.roll_number == request.username) |
        (Student.email == request.username)
    ).first()
    
    if not student:
        print(f"Student not found with username: {request.username}")
        # For demo, let's create a test student if none exists
        if request.username == "demo" or request.username == "test":
            # Create a demo student for testing
            demo_student = Student(
                student_id="VBPS-2024-1001",
                first_name="Demo",
                last_name="Student",
                email="demo@vidyabharati.edu.in",
                phone="9999999999",
                class_name="10",
                section="A",
                roll_number="DEMO001",
                parent_name="Demo Parent",
                status="active"
            )
            db.add(demo_student)
            db.commit()
            db.refresh(demo_student)
            student = demo_student
            print(f"Created demo student with ID: {student.id}")
        else:
            raise HTTPException(status_code=401, detail="Invalid credentials. Use Student ID as username")
    
    # Check password - for demo, accept 'student123' or roll_number
    if request.password == "student123" or request.password == student.roll_number or request.password == "demo123":
        token = create_student_token(student.id)
        
        return {
            "access_token": token,
            "token_type": "bearer",
            "student": {
                "id": student.id,
                "student_id": student.student_id,
                "name": f"{student.first_name} {student.last_name}",
                "class_name": student.class_name,
                "section": student.section,
                "email": student.email,
                "roll_number": student.roll_number
            }
        }
    
    print(f"Password mismatch for student: {student.student_id}")
    raise HTTPException(status_code=401, detail="Invalid password. Try 'student123'")

@router.get("/student/materials")
def get_student_materials(
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """Get all study materials assigned to the logged-in student"""
    distributions = db.query(MaterialDistribution).filter(
        MaterialDistribution.student_id == current_student.id
    ).all()
    
    materials = []
    for dist in distributions:
        material = db.query(StudyMaterial).filter(StudyMaterial.id == dist.material_id).first()
        if material:
            materials.append({
                "id": material.id,
                "title": material.title,
                "description": material.description,
                "subject": material.subject,
                "material_type": material.material_type,
                "file_url": material.file_url,
                "assigned_date": dist.distribution_date,
                "due_date": dist.due_date,
                "status": dist.status,
                "completion_percentage": dist.completion_percentage
            })
    
    return materials

@router.put("/student/materials/{material_id}/progress")
def update_material_progress(
    material_id: int,
    completion_percentage: int,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """Update student's progress on a study material"""
    distribution = db.query(MaterialDistribution).filter(
        MaterialDistribution.material_id == material_id,
        MaterialDistribution.student_id == current_student.id
    ).first()
    
    if not distribution:
        raise HTTPException(status_code=404, detail="Material not assigned to you")
    
    distribution.completion_percentage = completion_percentage
    distribution.last_accessed = datetime.now()
    
    if completion_percentage >= 100:
        distribution.status = "completed"
    
    db.commit()
    
    return {
        "message": "Progress updated",
        "completion_percentage": completion_percentage,
        "status": distribution.status
    }

@router.get("/student/info")
def get_student_info(
    current_student: Student = Depends(get_current_student)
):
    """Get current student information"""
    return {
        "id": current_student.id,
        "student_id": current_student.student_id,
        "name": f"{current_student.first_name} {current_student.last_name}",
        "class": current_student.class_name,
        "section": current_student.section,
        "email": current_student.email,
        "phone": current_student.phone,
        "parent_name": current_student.parent_name
    }
