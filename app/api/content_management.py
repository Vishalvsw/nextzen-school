from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, date
from app.database import get_db
from app.models import (
    GalleryImage, Event, EventRegistration, Notice, AcademicResult, 
    ExamSchedule, Achievement, Newsletter, Subscriber, Student
)
from app.schemas import (
    GalleryImageCreate, EventCreate, NoticeCreate, 
    AcademicResultCreate, AchievementCreate, SubscriberCreate
)
from app.api.auth import get_current_admin
import os
import shutil
import random
import string

router = APIRouter()

# ==================== GALLERY MANAGEMENT ====================

@router.post("/gallery/upload")
async def upload_gallery_image(
    title: str = Form(...),
    description: str = Form(None),
    category: str = Form(...),
    display_order: int = Form(0),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    # Create upload directory
    upload_dir = "uploads/gallery"
    os.makedirs(upload_dir, exist_ok=True)
    
    # Save image
    file_extension = file.filename.split('.')[-1]
    file_name = f"gallery_{datetime.now().strftime('%Y%m%d%H%M%S')}_{random.randint(1000,9999)}.{file_extension}"
    file_path = os.path.join(upload_dir, file_name)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    image_url = f"/uploads/gallery/{file_name}"
    
    db_image = GalleryImage(
        title=title,
        description=description,
        category=category,
        image_url=image_url,
        uploaded_by=current_admin.id,
        display_order=display_order
    )
    
    db.add(db_image)
    db.commit()
    db.refresh(db_image)
    
    return {"message": "Image uploaded successfully", "image": db_image}

@router.get("/gallery/images")
def get_gallery_images(
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(GalleryImage).filter(GalleryImage.is_active == True)
    if category:
        query = query.filter(GalleryImage.category == category)
    return query.order_by(GalleryImage.display_order).all()

@router.delete("/gallery/{image_id}")
def delete_gallery_image(
    image_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    image = db.query(GalleryImage).filter(GalleryImage.id == image_id).first()
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    
    # Delete file from disk
    if image.image_url:
        file_path = image.image_url.replace("/uploads/", "uploads/")
        if os.path.exists(file_path):
            os.remove(file_path)
    
    db.delete(image)
    db.commit()
    return {"message": "Image deleted successfully"}

# ==================== EVENT MANAGEMENT ====================

@router.post("/events")
def create_event(
    event: EventCreate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    db_event = Event(
        created_by=current_admin.id,
        **event.dict()
    )
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event

@router.get("/events")
def get_events(
    event_type: Optional[str] = None,
    upcoming: bool = True,
    db: Session = Depends(get_db)
):
    query = db.query(Event).filter(Event.is_active == True)
    
    if event_type:
        query = query.filter(Event.event_type == event_type)
    
    if upcoming:
        query = query.filter(Event.event_date >= datetime.now())
    
    return query.order_by(Event.event_date).all()

@router.put("/events/{event_id}")
def update_event(
    event_id: int,
    event_update: EventCreate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    for key, value in event_update.dict().items():
        setattr(event, key, value)
    
    db.commit()
    return event

@router.delete("/events/{event_id}")
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    db.delete(event)
    db.commit()
    return {"message": "Event deleted successfully"}

@router.post("/events/{event_id}/register")
def register_for_event(
    event_id: int,
    student_name: str,
    student_class: str,
    parent_name: str,
    email: str,
    phone: str,
    db: Session = Depends(get_db)
):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Check capacity
    if event.max_participants and event.current_registrations >= event.max_participants:
        raise HTTPException(status_code=400, detail="Event is full")
    
    registration = EventRegistration(
        event_id=event_id,
        student_name=student_name,
        student_class=student_class,
        parent_name=parent_name,
        email=email,
        phone=phone
    )
    
    event.current_registrations += 1
    
    db.add(registration)
    db.commit()
    
    return {"message": "Registration successful", "registration_id": registration.id}

# ==================== NOTICE MANAGEMENT ====================

@router.post("/notices")
def create_notice(
    notice: NoticeCreate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    db_notice = Notice(
        created_by=current_admin.id,
        **notice.dict()
    )
    db.add(db_notice)
    db.commit()
    db.refresh(db_notice)
    return db_notice

@router.get("/notices")
def get_notices(
    notice_type: Optional[str] = None,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    query = db.query(Notice).filter(
        Notice.is_active == True,
        Notice.start_date <= datetime.now()
    )
    
    if notice_type:
        query = query.filter(Notice.notice_type == notice_type)
    
    return query.order_by(Notice.priority.desc(), Notice.created_at.desc()).limit(limit).all()

@router.put("/notices/{notice_id}/view")
def increment_notice_view(notice_id: int, db: Session = Depends(get_db)):
    notice = db.query(Notice).filter(Notice.id == notice_id).first()
    if notice:
        notice.views_count += 1
        db.commit()
    return {"message": "View counted"}

@router.delete("/notices/{notice_id}")
def delete_notice(
    notice_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    notice = db.query(Notice).filter(Notice.id == notice_id).first()
    if not notice:
        raise HTTPException(status_code=404, detail="Notice not found")
    
    db.delete(notice)
    db.commit()
    return {"message": "Notice deleted successfully"}

# ==================== ACHIEVEMENT MANAGEMENT ====================

@router.post("/achievements")
def add_achievement(
    achievement: AchievementCreate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    db_achievement = Achievement(
        created_by=current_admin.id,
        **achievement.dict()
    )
    db.add(db_achievement)
    db.commit()
    db.refresh(db_achievement)
    return db_achievement

@router.get("/achievements")
def get_achievements(
    featured_only: bool = False,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    query = db.query(Achievement)
    if featured_only:
        query = query.filter(Achievement.is_featured == True)
    return query.order_by(Achievement.date_awarded.desc()).limit(limit).all()

@router.delete("/achievements/{achievement_id}")
def delete_achievement(
    achievement_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    achievement = db.query(Achievement).filter(Achievement.id == achievement_id).first()
    if not achievement:
        raise HTTPException(status_code=404, detail="Achievement not found")
    
    db.delete(achievement)
    db.commit()
    return {"message": "Achievement deleted successfully"}

# ==================== SUBSCRIBER MANAGEMENT ====================

@router.post("/subscribe")
def subscribe(
    subscriber: SubscriberCreate,
    db: Session = Depends(get_db)
):
    existing = db.query(Subscriber).filter(Subscriber.email == subscriber.email).first()
    if existing:
        existing.is_active = True
        db.commit()
        return {"message": "Already subscribed", "subscriber": existing}
    
    db_subscriber = Subscriber(**subscriber.dict())
    db.add(db_subscriber)
    db.commit()
    db.refresh(db_subscriber)
    return {"message": "Subscribed successfully", "subscriber": db_subscriber}

@router.get("/subscribers")
def get_subscribers(
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    return db.query(Subscriber).filter(Subscriber.is_active == True).all()

# ==================== DASHBOARD STATS ====================

@router.get("/content-stats")
def get_content_stats(
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    return {
        "total_images": db.query(GalleryImage).count(),
        "total_events": db.query(Event).filter(Event.event_date >= datetime.now()).count(),
        "active_notices": db.query(Notice).filter(Notice.is_active == True).count(),
        "total_achievements": db.query(Achievement).count(),
        "total_subscribers": db.query(Subscriber).filter(Subscriber.is_active == True).count()
    }
