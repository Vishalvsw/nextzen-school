from fastapi import APIRouter
from typing import Dict, Any

router = APIRouter()

# School Information Configuration
SCHOOL_INFO = {
    "name": "Vidya Bharati Public School",
    "short_name": "VBPS",
    "tagline": "विद्या परम भूषणम् | Knowledge is the Ultimate Ornament",
    "established": 1995,
    "affiliation": "CBSE Affiliated",
    "board": "Central Board of Secondary Education (CBSE)",
    "principal": "Dr. Mrs. S. Radhakrishnan",
    "contact": {
        "phone": "+91 1234567890",
        "email": "info@vidyabharati.edu.in",
        "address": "123 Education Street, Civil Lines, New Delhi - 110001",
        "city": "New Delhi",
        "state": "Delhi",
        "pincode": "110001"
    },
    "social_media": {
        "facebook": "https://facebook.com/vidyabharati",
        "twitter": "https://twitter.com/vidyabharati",
        "instagram": "https://instagram.com/vidyabharati",
        "youtube": "https://youtube.com/vidyabharati"
    },
    "timings": {
        "school": "8:00 AM - 2:30 PM",
        "office": "9:00 AM - 4:00 PM",
        "working_days": "Monday to Saturday"
    },
    "stats": {
        "students": 2500,
        "teachers": 120,
        "classrooms": 65,
        "labs": 8,
        "library_books": 15000
    },
    "vision": "To empower every student with knowledge, skills, and values to become responsible global citizens.",
    "mission": "• Provide quality education accessible to all\n• Foster holistic development\n• Encourage innovation and critical thinking\n• Build strong character and values",
    "colors": ["#1e40af", "#3b82f6", "#eab308"],
    "logo_url": "/logo/vidya-bharati-logo.png"
}

@router.get("/school-info")
def get_school_info() -> Dict[str, Any]:
    """Get school information"""
    return SCHOOL_INFO

@router.put("/school-info")
def update_school_info(info: Dict[str, Any]) -> Dict[str, Any]:
    """Update school information (admin only)"""
    # This would normally require authentication
    SCHOOL_INFO.update(info)
    return {"message": "School information updated successfully", "data": SCHOOL_INFO}

@router.get("/school-stats")
def get_school_stats() -> Dict[str, Any]:
    """Get school statistics for website"""
    return SCHOOL_INFO["stats"]
