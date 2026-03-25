"""
High School Management System API

A super simple FastAPI application that allows students to view and sign up
for extracurricular activities at Mergington High School.
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import os
from pathlib import Path

app = FastAPI(title="Mergington High School API",
              description="API for viewing and signing up for extracurricular activities")

# Mount the static files directory
current_dir = Path(__file__).parent
app.mount("/static", StaticFiles(directory=os.path.join(Path(__file__).parent,
          "static")), name="static")

# ============ DATA MODELS ============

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

class ParticipantRecord(BaseModel):
    """Staff logging entry for a participant"""
    student_id: str
    participant_name: str
    guardian_info: Optional[str] = None

class ActivityRecord(BaseModel):
    """Enhanced activity record with comprehensive fields"""
    name: str
    description: str
    venue: Optional[str] = None
    schedule: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    max_participants: int
    level: Optional[str] = None
    sponsors: Optional[List[str]] = None
    participants: List[str] = []

# ============ IN-MEMORY DATABASE ============

# In-memory activity database with expanded fields
activities = {
    "Chess Club": {
        "name": "Chess Club",
        "description": "Learn strategies and compete in chess tournaments",
        "venue": "Room 205",
        "schedule": "Fridays, 3:30 PM - 5:00 PM",
        "start_date": "2026-01-15",
        "end_date": "2026-06-30",
        "max_participants": 12,
        "level": "Intermediate",
        "sponsors": ["Mathematics Department"],
        "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
    },
    "Programming Class": {
        "name": "Programming Class",
        "description": "Learn programming fundamentals and build software projects",
        "venue": "Computer Lab A",
        "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
        "start_date": "2026-01-20",
        "end_date": "2026-05-30",
        "max_participants": 20,
        "level": "Beginner",
        "sponsors": ["Computer Science Department", "Tech Industry Partners"],
        "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
    },
    "Gym Class": {
        "name": "Gym Class",
        "description": "Physical education and sports activities",
        "venue": "Main Gymnasium",
        "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
        "start_date": "2026-01-10",
        "end_date": "2026-06-30",
        "max_participants": 30,
        "level": "All Levels",
        "sponsors": ["Athletics Department"],
        "participants": ["john@mergington.edu", "olivia@mergington.edu"]
    },
    "Soccer Team": {
        "name": "Soccer Team",
        "description": "Join the school soccer team and compete in matches",
        "venue": "Athletic Field",
        "schedule": "Tuesdays and Thursdays, 4:00 PM - 5:30 PM",
        "start_date": "2026-02-01",
        "end_date": "2026-05-31",
        "max_participants": 22,
        "level": "Competitive",
        "sponsors": ["Athletics Department"],
        "participants": ["liam@mergington.edu", "noah@mergington.edu"]
    },
    "Basketball Team": {
        "name": "Basketball Team",
        "description": "Practice and play basketball with the school team",
        "venue": "Main Gymnasium",
        "schedule": "Wednesdays and Fridays, 3:30 PM - 5:00 PM",
        "start_date": "2026-01-15",
        "end_date": "2026-04-30",
        "max_participants": 15,
        "level": "Competitive",
        "sponsors": ["Athletics Department"],
        "participants": ["ava@mergington.edu", "mia@mergington.edu"]
    },
    "Art Club": {
        "name": "Art Club",
        "description": "Explore your creativity through painting and drawing",
        "venue": "Art Studio",
        "schedule": "Thursdays, 3:30 PM - 5:00 PM",
        "start_date": "2026-01-16",
        "end_date": "2026-06-30",
        "max_participants": 15,
        "level": "All Levels",
        "sponsors": ["Fine Arts Department"],
        "participants": ["amelia@mergington.edu", "harper@mergington.edu"]
    },
    "Drama Club": {
        "name": "Drama Club",
        "description": "Act, direct, and produce plays and performances",
        "venue": "Auditorium",
        "schedule": "Mondays and Wednesdays, 4:00 PM - 5:30 PM",
        "start_date": "2026-01-13",
        "end_date": "2026-05-31",
        "max_participants": 20,
        "level": "All Levels",
        "sponsors": ["Performing Arts Department"],
        "participants": ["ella@mergington.edu", "scarlett@mergington.edu"]
    },
    "Math Club": {
        "name": "Math Club",
        "description": "Solve challenging problems and participate in math competitions",
        "venue": "Room 101",
        "schedule": "Tuesdays, 3:30 PM - 4:30 PM",
        "start_date": "2026-01-14",
        "end_date": "2026-06-30",
        "max_participants": 10,
        "level": "Advanced",
        "sponsors": ["Mathematics Department"],
        "participants": ["james@mergington.edu", "benjamin@mergington.edu"]
    },
    "Debate Team": {
        "name": "Debate Team",
        "description": "Develop public speaking and argumentation skills",
        "venue": "Room 301",
        "schedule": "Fridays, 4:00 PM - 5:30 PM",
        "start_date": "2026-01-17",
        "end_date": "2026-06-30",
        "max_participants": 12,
        "level": "Competitive",
        "sponsors": ["English Department"],
        "participants": ["charlotte@mergington.edu", "henry@mergington.edu"]
    }
}

# In-memory student database
students = {
    "S001": {
        "student_id": "S001",
        "name": "Michael Johnson",
        "email": "michael@mergington.edu",
        "phone": "555-0101",
        "semester": "Spring 2026",
        "gender": "Male",
        "guardian_name": "Robert Johnson",
        "college_name": "Science"
    },
    "S002": {
        "student_id": "S002",
        "name": "Emma Williams",
        "email": "emma@mergington.edu",
        "phone": "555-0102",
        "semester": "Spring 2026",
        "gender": "Female",
        "guardian_name": "Linda Williams",
        "college_name": "Technology"
    },
    "S003": {
        "student_id": "S003",
        "name": "John Davis",
        "email": "john@mergington.edu",
        "phone": "555-0103",
        "semester": "Spring 2026",
        "gender": "Male",
        "guardian_name": "James Davis",
        "college_name": "Sports"
    }
}

# In-memory staff activity logging records
activity_logs = []


@app.get("/")
def root():
    return RedirectResponse(url="/static/index.html")


@app.get("/activities")
def get_activities():
    return activities


@app.post("/activities/{activity_name}/signup")
def signup_for_activity(activity_name: str, email: str):
    """Sign up a student for an activity"""
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Get the specific activity
    activity = activities[activity_name]

    # Validate student is not already signed up
    if email in activity["participants"]:
        raise HTTPException(
            status_code=400,
            detail="Student is already signed up"
        )

    # Add student
    activity["participants"].append(email)
    return {"message": f"Signed up {email} for {activity_name}"}


@app.delete("/activities/{activity_name}/unregister")
def unregister_from_activity(activity_name: str, email: str):
    """Unregister a student from an activity"""
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Get the specific activity
    activity = activities[activity_name]

    # Validate student is signed up
    if email not in activity["participants"]:
        raise HTTPException(
            status_code=400,
            detail="Student is not signed up for this activity"
        )

    # Remove student
    activity["participants"].remove(email)
    return {"message": f"Unregistered {email} from {activity_name}"}


# ============ STUDENT MANAGEMENT ENDPOINTS ============

@app.get("/students")
def get_students():
    """Get all student records"""
    return students


@app.get("/students/{student_id}")
def get_student(student_id: str):
    """Get a specific student record"""
    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found")
    return students[student_id]


@app.post("/students")
def add_or_update_student(student: StudentInfo):
    """Add or update a student record"""
    students[student.student_id] = student.dict()
    return {"message": f"Student {student.student_id} saved successfully", "student": student}


# ============ ACTIVITY LOGGING ENDPOINTS ============

@app.get("/activity-logs")
def get_activity_logs():
    """Get all staff activity logs"""
    return activity_logs


@app.post("/activity-logs")
def create_activity_log(
    activity_name: str,
    student_id: str,
    participant_name: str,
    guardian_info: Optional[str] = None
):
    """
    Staff logs a student's participation in an activity.
    This creates a record of attendance/participation.
    """
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")
    
    # Create log entry
    log_entry = {
        "activity_name": activity_name,
        "student_id": student_id,
        "participant_name": participant_name,
        "guardian_info": guardian_info,
        "timestamp": datetime.now().isoformat()
    }
    
    activity_logs.append(log_entry)
    return {"message": "Activity logged successfully", "log": log_entry}
