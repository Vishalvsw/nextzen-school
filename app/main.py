from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.database import engine, Base
from app.api import auth, students, fees, dashboard
from app.api import content_management
from dotenv import load_dotenv
import os

load_dotenv()

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="School Management ERP API", version="2.0.0")

# Mount static files for uploads
os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(students.router, prefix="/api/students", tags=["Students"])
app.include_router(fees.router, prefix="/api/fees", tags=["Fees"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])
app.include_router(content_management.router, prefix="/api/content", tags=["Content Management"])

@app.get("/")
def root():
    return {"message": "School Management ERP API", "status": "running", "version": "2.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
# Add after other imports
from app.api import school_info

# Add after other routers
app.include_router(school_info.router, prefix="/api/school", tags=["School Information"])
# Add to existing imports
from app.api import student_auth, whatsapp_integration

# Add routers
app.include_router(student_auth.router, prefix="/api/auth", tags=["Student Authentication"])
app.include_router(whatsapp_integration.router, prefix="/api/whatsapp", tags=["WhatsApp Integration"])
