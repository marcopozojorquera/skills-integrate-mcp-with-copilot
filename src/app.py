"""
High School Management System API

A FastAPI application that allows students to view and sign up
for extracurricular activities at Mergington High School.
Uses SQLite for persistent data storage.
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import os
from pathlib import Path

# Import database models and utilities
from database import init_db, get_db, Student, Activity, Participant, ActivityLog
from sqlalchemy.orm import Session

app = FastAPI(title="Mergington High School API",
              description="API for viewing and signing up for extracurricular activities")

# Mount the static files directory
current_dir = Path(__file__).parent
app.mount("/static", StaticFiles(directory=os.path.join(Path(__file__).parent,
          "static")), name="static")

# Initialize database on startup
@app.on_event("startup")
def startup():
    init_db()


# ============ PYDANTIC MODELS FOR API REQUESTS/RESPONSES ============

class StudentInfo(BaseModel):
    """Student information record"""
    student_id: str
    name: str
    email: str
    phone: Optional[str] = None
    semester: Optional[str] = None
    gender: Optional[str] = None
    guardian_name: Optional[str] = None
    college_name: Optional[str] = None


class ActivityCreate(BaseModel):
    """Activity creation/update request"""
    name: str
    description: str
    venue: Optional[str] = None
    schedule: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    max_participants: int
    level: Optional[str] = None
    sponsors: Optional[List[str]] = None


# ============ ENDPOINTS ============

@app.get("/")
def root():
    return RedirectResponse(url="/static/index.html")


# ============ STUDENT ENDPOINTS ============

@app.get("/students")
def get_students(db: Session = Depends(get_db)):
    """Get all student records"""
    students = db.query(Student).all()
    return [student.to_dict() for student in students]


@app.get("/students/{student_id}")
def get_student(student_id: str, db: Session = Depends(get_db)):
    """Get a specific student record"""
    student = db.query(Student).filter(Student.student_id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student.to_dict()


@app.post("/students")
def add_or_update_student(student_data: StudentInfo, db: Session = Depends(get_db)):
    """Add or update a student record"""
    # Check if student exists
    existing = db.query(Student).filter(Student.student_id == student_data.student_id).first()
    
    if existing:
        # Update existing
        for key, value in student_data.dict().items():
            setattr(existing, key, value)
        existing.updated_at = datetime.now()
    else:
        # Create new
        existing = Student(**student_data.dict())
    
    db.add(existing)
    db.commit()
    db.refresh(existing)
    return {"message": f"Student {student_data.student_id} saved successfully", "student": existing.to_dict()}


# ============ ACTIVITY ENDPOINTS ============

@app.get("/activities")
def get_activities(db: Session = Depends(get_db)):
    """Get all activities with participant counts"""
    activities = db.query(Activity).all()
    return [activity.to_dict() for activity in activities]


@app.get("/activities/{activity_name}")
def get_activity(activity_name: str, db: Session = Depends(get_db)):
    """Get a specific activity"""
    activity = db.query(Activity).filter(Activity.name == activity_name).first()
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    return activity.to_dict()


@app.post("/activities/{activity_name}/signup")
def signup_for_activity(activity_name: str, email: str, db: Session = Depends(get_db)):
    """Sign up a student for an activity"""
    # Validate activity exists
    activity = db.query(Activity).filter(Activity.name == activity_name).first()
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Check if student is already signed up
    existing = db.query(Participant).filter(
        Participant.activity_name == activity_name,
        Participant.email == email
    ).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Student is already signed up"
        )

    # Check capacity
    participant_count = db.query(Participant).filter(
        Participant.activity_name == activity_name
    ).count()
    if participant_count >= activity.max_participants:
        raise HTTPException(
            status_code=400,
            detail="Activity is at maximum capacity"
        )

    # Add participant
    participant = Participant(activity_name=activity_name, email=email)
    db.add(participant)
    db.commit()
    return {"message": f"Signed up {email} for {activity_name}"}


@app.delete("/activities/{activity_name}/unregister")
def unregister_from_activity(activity_name: str, email: str, db: Session = Depends(get_db)):
    """Unregister a student from an activity"""
    # Validate activity exists
    activity = db.query(Activity).filter(Activity.name == activity_name).first()
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Find and remove participant
    participant = db.query(Participant).filter(
        Participant.activity_name == activity_name,
        Participant.email == email
    ).first()
    if not participant:
        raise HTTPException(
            status_code=400,
            detail="Student is not signed up for this activity"
        )

    db.delete(participant)
    db.commit()
    return {"message": f"Unregistered {email} from {activity_name}"}


# ============ ACTIVITY LOGGING ENDPOINTS ============

@app.get("/activity-logs")
def get_activity_logs(db: Session = Depends(get_db)):
    """Get all staff activity logs"""
    logs = db.query(ActivityLog).all()
    return [log.to_dict() for log in logs]


@app.get("/activity-logs/{log_id}")
def get_activity_log(log_id: int, db: Session = Depends(get_db)):
    """Get a specific activity log"""
    log = db.query(ActivityLog).filter(ActivityLog.id == log_id).first()
    if not log:
        raise HTTPException(status_code=404, detail="Log not found")
    return log.to_dict()


@app.post("/activity-logs")
def create_activity_log(
    activity_name: str,
    student_id: str,
    participant_name: str,
    guardian_info: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Staff logs a student's participation in an activity.
    This creates a record of attendance/participation.
    """
    # Validate activity exists
    activity = db.query(Activity).filter(Activity.name == activity_name).first()
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    
    # Validate student exists (optional - staff might log for non-registered students)
    # For now, we allow logging without strict validation to support off-campus activities
    
    # Create log entry
    log_entry = ActivityLog(
        activity_name=activity_name,
        student_id=student_id,
        participant_name=participant_name,
        guardian_info=guardian_info
    )
    
    db.add(log_entry)
    db.commit()
    db.refresh(log_entry)
    return {"message": "Activity logged successfully", "log": log_entry.to_dict()}
