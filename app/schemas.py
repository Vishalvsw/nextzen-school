from pydantic import BaseModel, EmailStr
from datetime import date, datetime
from typing import Optional

# Student Schemas
class StudentBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    address: Optional[str] = None
    class_name: str
    section: Optional[str] = None
    parent_name: Optional[str] = None
    parent_phone: Optional[str] = None

class StudentCreate(StudentBase):
    pass

class StudentResponse(StudentBase):
    id: int
    student_id: str
    roll_number: Optional[str] = None
    admission_date: date
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Fee Payment Schemas
class FeePaymentBase(BaseModel):
    student_id: int
    amount: float
    payment_mode: str
    payment_for: str
    month: Optional[str] = None
    year: int

class FeePaymentCreate(FeePaymentBase):
    pass

class FeePaymentResponse(FeePaymentBase):
    id: int
    payment_date: date
    receipt_number: str
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Admin Schemas
class AdminLogin(BaseModel):
    username: str
    password: str

class AdminResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: str
    role: str
    
    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    admin: AdminResponse

# Dashboard Schemas
class DashboardStats(BaseModel):
    total_students: int
    fees_collected: float
    fees_pending: float
    active_students: int

# Content Management Schemas
class GalleryImageBase(BaseModel):
    title: str
    description: Optional[str] = None
    category: str
    display_order: int = 0

class GalleryImageCreate(GalleryImageBase):
    pass

class GalleryImageResponse(GalleryImageBase):
    id: int
    image_url: str
    thumbnail_url: Optional[str] = None
    uploaded_by: int
    upload_date: datetime
    is_active: bool
    views_count: int
    
    class Config:
        from_attributes = True

class EventBase(BaseModel):
    title: str
    description: Optional[str] = None
    event_date: datetime
    end_date: Optional[datetime] = None
    venue: Optional[str] = None
    event_type: str
    banner_url: Optional[str] = None
    registration_link: Optional[str] = None
    max_participants: Optional[int] = None

class EventCreate(EventBase):
    pass

class EventResponse(EventBase):
    id: int
    current_registrations: int
    created_by: int
    created_at: datetime
    is_active: bool
    
    class Config:
        from_attributes = True

class NoticeBase(BaseModel):
    title: str
    content: str
    notice_type: str
    priority: int = 0
    target_audience: str = "all"
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

class NoticeCreate(NoticeBase):
    pass

class NoticeResponse(NoticeBase):
    id: int
    created_by: int
    created_at: datetime
    is_active: bool
    views_count: int
    
    class Config:
        from_attributes = True

class AcademicResultBase(BaseModel):
    student_id: int
    exam_name: str
    exam_year: int
    exam_month: Optional[str] = None
    subject: str
    marks_obtained: float
    total_marks: float
    remarks: Optional[str] = None

class AcademicResultCreate(AcademicResultBase):
    pass

class AcademicResultResponse(AcademicResultBase):
    id: int
    percentage: float
    grade: str
    result_status: str
    published_by: int
    published_date: datetime
    is_published: bool
    
    class Config:
        from_attributes = True

class AchievementBase(BaseModel):
    title: str
    description: Optional[str] = None
    student_name: str
    class_name: Optional[str] = None
    achievement_type: str
    award_name: Optional[str] = None
    date_awarded: Optional[date] = None
    certificate_url: Optional[str] = None
    image_url: Optional[str] = None
    is_featured: bool = False

class AchievementCreate(AchievementBase):
    pass

class AchievementResponse(AchievementBase):
    id: int
    created_by: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class SubscriberBase(BaseModel):
    email: EmailStr
    name: Optional[str] = None
    subscription_type: str = "newsletter"

class SubscriberCreate(SubscriberBase):
    pass

class SubscriberResponse(SubscriberBase):
    id: int
    subscribed_date: datetime
    is_active: bool
    
    class Config:
        from_attributes = True

# Study Material Distribution Schemas
class MaterialDistributionBase(BaseModel):
    material_id: int
    student_id: int
    due_date: Optional[date] = None

class MaterialDistributionCreate(MaterialDistributionBase):
    pass

class MaterialDistributionResponse(MaterialDistributionBase):
    id: int
    distributed_by: int
    distribution_date: datetime
    status: str
    completion_percentage: int
    last_accessed: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Student Follow-up Schemas
class StudentFollowUpBase(BaseModel):
    student_id: int
    follow_up_type: str
    title: str
    description: Optional[str] = None
    scheduled_date: datetime
    priority: str = "medium"

class StudentFollowUpCreate(StudentFollowUpBase):
    pass

class StudentFollowUpResponse(StudentFollowUpBase):
    id: int
    follow_up_by: int
    status: str
    outcome: Optional[str] = None
    completed_date: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

# Student Auth Schemas
class StudentLogin(BaseModel):
    username: str
    password: str

class StudentTokenResponse(BaseModel):
    access_token: str
    token_type: str
    student: dict

class StudentInfo(BaseModel):
    id: int
    student_id: str
    name: str
    class_name: str
    section: Optional[str] = None
    email: EmailStr
    
    class Config:
        from_attributes = True
