from sqlalchemy import Column, Integer, String, Float, Date, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.sql import func
from app.database import Base

class Student(Base):
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String(20), unique=True, nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    phone = Column(String(20))
    date_of_birth = Column(Date)
    gender = Column(String(10))
    address = Column(Text)
    class_name = Column("class", String(50), nullable=False)
    section = Column(String(10))
    roll_number = Column(String(20))
    admission_date = Column(Date, default=func.current_date())
    parent_name = Column(String(200))
    parent_phone = Column(String(20))
    status = Column(String(20), default="active")
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

class FeePayment(Base):
    __tablename__ = "fee_payments"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    payment_date = Column(Date, default=func.current_date())
    amount = Column(Float, nullable=False)
    payment_mode = Column(String(50))
    transaction_id = Column(String(100))
    receipt_number = Column(String(50), unique=True)
    payment_for = Column(String(100))
    month = Column(String(20))
    year = Column(Integer)
    status = Column(String(20), default="completed")
    remarks = Column(Text)
    created_at = Column(DateTime, default=func.now())

class Admin(Base):
    __tablename__ = "admins"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(200))
    role = Column(String(50), default="admin")
    is_active = Column(Boolean, default=True)
    last_login = Column(DateTime)
    created_at = Column(DateTime, default=func.now())

# Study Material Model
class StudyMaterial(Base):
    __tablename__ = "study_materials"
    
    id = Column(Integer, primary_key=True, index=True)
    material_id = Column(String(50), unique=True, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    subject = Column(String(100))
    class_name = Column("class", String(50))
    material_type = Column(String(50))  # PDF, Video, Assignment, Notes, Quiz
    file_url = Column(String(500))
    file_size = Column(String(50))
    uploaded_by = Column(Integer, ForeignKey("admins.id"))
    upload_date = Column(DateTime, default=func.now())
    is_active = Column(Boolean, default=True)
    total_downloads = Column(Integer, default=0)
    tags = Column(String(200))
    created_at = Column(DateTime, default=func.now())

# Material Distribution Model
class MaterialDistribution(Base):
    __tablename__ = "material_distributions"
    
    id = Column(Integer, primary_key=True, index=True)
    material_id = Column(Integer, ForeignKey("study_materials.id"))
    student_id = Column(Integer, ForeignKey("students.id"))
    distributed_by = Column(Integer, ForeignKey("admins.id"))
    distribution_date = Column(DateTime, default=func.now())
    due_date = Column(Date)
    status = Column(String(50), default="distributed")  # distributed, viewed, completed, overdue
    access_count = Column(Integer, default=0)
    last_accessed = Column(DateTime)
    completion_percentage = Column(Integer, default=0)
    notes = Column(Text)

# Student Follow-ups Model
class StudentFollowUp(Base):
    __tablename__ = "student_followups"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    follow_up_by = Column(Integer, ForeignKey("admins.id"))
    follow_up_type = Column(String(50))  # academic, behavioral, attendance, general
    title = Column(String(200), nullable=False)
    description = Column(Text)
    scheduled_date = Column(DateTime)
    completed_date = Column(DateTime)
    status = Column(String(50), default="scheduled")  # scheduled, completed, cancelled
    priority = Column(String(20), default="medium")  # high, medium, low
    outcome = Column(Text)
    next_follow_up_date = Column(DateTime)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

# Student Tracking Model (for overall progress)
class StudentTracking(Base):
    __tablename__ = "student_tracking"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), unique=True)
    total_materials_assigned = Column(Integer, default=0)
    total_materials_completed = Column(Integer, default=0)
    average_completion_rate = Column(Float, default=0.0)
    last_follow_up_date = Column(DateTime)
    next_follow_up_date = Column(DateTime)
    overall_status = Column(String(50), default="active")
    notes = Column(Text)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

# Gallery Management
class GalleryImage(Base):
    __tablename__ = "gallery_images"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    category = Column(String(50))  # campus, events, achievements, sports, cultural
    image_url = Column(String(500), nullable=False)
    thumbnail_url = Column(String(500))
    uploaded_by = Column(Integer, ForeignKey("admins.id"))
    upload_date = Column(DateTime, default=func.now())
    display_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    views_count = Column(Integer, default=0)

# Events Management
class Event(Base):
    __tablename__ = "events"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    event_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime)
    venue = Column(String(200))
    event_type = Column(String(50))  # academic, sports, cultural, workshop, meeting
    banner_url = Column(String(500))
    registration_link = Column(String(500))
    max_participants = Column(Integer)
    current_registrations = Column(Integer, default=0)
    created_by = Column(Integer, ForeignKey("admins.id"))
    created_at = Column(DateTime, default=func.now())
    is_active = Column(Boolean, default=True)

# Event Registration
class EventRegistration(Base):
    __tablename__ = "event_registrations"
    
    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"))
    student_name = Column(String(200), nullable=False)
    student_class = Column(String(50))
    parent_name = Column(String(200))
    email = Column(String(255), nullable=False)
    phone = Column(String(20))
    registration_date = Column(DateTime, default=func.now())
    status = Column(String(50), default="registered")  # registered, attended, cancelled

# Notice Board
class Notice(Base):
    __tablename__ = "notices"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    notice_type = Column(String(50))  # important, general, emergency, holiday
    priority = Column(Integer, default=0)  # 0=normal, 1=high, 2=urgent
    target_audience = Column(String(100))  # all, students, parents, teachers
    start_date = Column(DateTime, default=func.now())
    end_date = Column(DateTime)
    created_by = Column(Integer, ForeignKey("admins.id"))
    created_at = Column(DateTime, default=func.now())
    is_active = Column(Boolean, default=True)
    views_count = Column(Integer, default=0)

# Results/Academic Results
class AcademicResult(Base):
    __tablename__ = "academic_results"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    exam_name = Column(String(100), nullable=False)  # Mid-term, Final, Quarterly
    exam_year = Column(Integer, nullable=False)
    exam_month = Column(String(20))
    subject = Column(String(100))
    marks_obtained = Column(Float)
    total_marks = Column(Float)
    percentage = Column(Float)
    grade = Column(String(5))
    result_status = Column(String(20))  # pass, fail, distinction
    remarks = Column(Text)
    published_by = Column(Integer, ForeignKey("admins.id"))
    published_date = Column(DateTime, default=func.now())
    is_published = Column(Boolean, default=False)

# Exam Schedule
class ExamSchedule(Base):
    __tablename__ = "exam_schedules"
    
    id = Column(Integer, primary_key=True, index=True)
    exam_name = Column(String(100), nullable=False)
    class_name = Column(String(50))
    subject = Column(String(100))
    exam_date = Column(Date, nullable=False)
    start_time = Column(String(20))
    end_time = Column(String(20))
    venue = Column(String(200))
    created_by = Column(Integer, ForeignKey("admins.id"))
    created_at = Column(DateTime, default=func.now())

# Achievements
class Achievement(Base):
    __tablename__ = "achievements"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    student_name = Column(String(200))
    class_name = Column(String(50))
    achievement_type = Column(String(50))  # academic, sports, cultural, innovation
    award_name = Column(String(200))
    date_awarded = Column(Date)
    certificate_url = Column(String(500))
    image_url = Column(String(500))
    created_by = Column(Integer, ForeignKey("admins.id"))
    created_at = Column(DateTime, default=func.now())
    is_featured = Column(Boolean, default=False)

# Newsletter
class Newsletter(Base):
    __tablename__ = "newsletters"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    issue_number = Column(String(50))
    pdf_url = Column(String(500))
    published_date = Column(Date)
    created_by = Column(Integer, ForeignKey("admins.id"))
    created_at = Column(DateTime, default=func.now())
    is_published = Column(Boolean, default=False)

# Subscribers
class Subscriber(Base):
    __tablename__ = "subscribers"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False)
    name = Column(String(200))
    subscription_type = Column(String(50), default="newsletter")  # newsletter, events, notices
    subscribed_date = Column(DateTime, default=func.now())
    is_active = Column(Boolean, default=True)
