"""
Database configuration and models for the activity management system.

Uses SQLite for persistent storage of student records and activity participation logs.
"""

from sqlalchemy import create_engine, Column, String, Integer, DateTime, Text, Table, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from pathlib import Path

# Database setup
DATABASE_URL = "sqlite:///./mergington_activities.db"
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ============ DATABASE MODELS ============

class Student(Base):
    """Student record in the database"""
    __tablename__ = "students"

    student_id = Column(String, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    phone = Column(String, nullable=True)
    semester = Column(String, nullable=True)
    gender = Column(String, nullable=True)
    guardian_name = Column(String, nullable=True)
    college_name = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    # Relationships
    activity_logs = relationship("ActivityLog", back_populates="student")

    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            "student_id": self.student_id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "semester": self.semester,
            "gender": self.gender,
            "guardian_name": self.guardian_name,
            "college_name": self.college_name,
        }


class Activity(Base):
    """Activity record in the database"""
    __tablename__ = "activities"

    name = Column(String, primary_key=True, index=True)
    description = Column(Text)
    venue = Column(String, nullable=True)
    schedule = Column(String)
    start_date = Column(String, nullable=True)
    end_date = Column(String, nullable=True)
    max_participants = Column(Integer)
    level = Column(String, nullable=True)
    sponsors = Column(JSON, nullable=True, default=[])
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    # Relationships
    logs = relationship("ActivityLog", back_populates="activity")
    participants = relationship("Participant", back_populates="activity")

    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            "name": self.name,
            "description": self.description,
            "venue": self.venue,
            "schedule": self.schedule,
            "start_date": self.start_date,
            "end_date": self.end_date,
            "max_participants": self.max_participants,
            "level": self.level,
            "sponsors": self.sponsors or [],
            "participants": [p.email for p in self.participants],
        }


class Participant(Base):
    """Participant in an activity (for student signup)"""
    __tablename__ = "participants"

    id = Column(Integer, primary_key=True, index=True)
    activity_name = Column(String, ForeignKey("activities.name"))
    email = Column(String)
    created_at = Column(DateTime, default=datetime.now)

    # Relationships
    activity = relationship("Activity", back_populates="participants")

    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            "activity_name": self.activity_name,
            "email": self.email,
        }


class ActivityLog(Base):
    """Staff activity logging record"""
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    activity_name = Column(String, ForeignKey("activities.name"))
    student_id = Column(String, ForeignKey("students.student_id"))
    participant_name = Column(String)
    guardian_info = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.now)

    # Relationships
    activity = relationship("Activity", back_populates="logs")
    student = relationship("Student", back_populates="activity_logs")

    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            "id": self.id,
            "activity_name": self.activity_name,
            "student_id": self.student_id,
            "participant_name": self.participant_name,
            "guardian_info": self.guardian_info,
            "timestamp": self.created_at.isoformat(),
        }


# ============ INITIALIZATION ============

def init_db():
    """Create all database tables and populate with initial data"""
    Base.metadata.create_all(bind=engine)
    populate_initial_data()


def populate_initial_data():
    """Populate database with initial sample data if empty"""
    db = SessionLocal()
    
    try:
        # Check if data already exists
        if db.query(Activity).first():
            return
        
        # Create initial activities
        initial_activities = [
            Activity(
                name="Chess Club",
                description="Learn strategies and compete in chess tournaments",
                venue="Room 205",
                schedule="Fridays, 3:30 PM - 5:00 PM",
                start_date="2026-01-15",
                end_date="2026-06-30",
                max_participants=12,
                level="Intermediate",
                sponsors=["Mathematics Department"]
            ),
            Activity(
                name="Programming Class",
                description="Learn programming fundamentals and build software projects",
                venue="Computer Lab A",
                schedule="Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
                start_date="2026-01-20",
                end_date="2026-05-30",
                max_participants=20,
                level="Beginner",
                sponsors=["Computer Science Department", "Tech Industry Partners"]
            ),
            Activity(
                name="Gym Class",
                description="Physical education and sports activities",
                venue="Main Gymnasium",
                schedule="Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
                start_date="2026-01-10",
                end_date="2026-06-30",
                max_participants=30,
                level="All Levels",
                sponsors=["Athletics Department"]
            ),
            Activity(
                name="Soccer Team",
                description="Join the school soccer team and compete in matches",
                venue="Athletic Field",
                schedule="Tuesdays and Thursdays, 4:00 PM - 5:30 PM",
                start_date="2026-02-01",
                end_date="2026-05-31",
                max_participants=22,
                level="Competitive",
                sponsors=["Athletics Department"]
            ),
            Activity(
                name="Basketball Team",
                description="Practice and play basketball with the school team",
                venue="Main Gymnasium",
                schedule="Wednesdays and Fridays, 3:30 PM - 5:00 PM",
                start_date="2026-01-15",
                end_date="2026-04-30",
                max_participants=15,
                level="Competitive",
                sponsors=["Athletics Department"]
            ),
            Activity(
                name="Art Club",
                description="Explore your creativity through painting and drawing",
                venue="Art Studio",
                schedule="Thursdays, 3:30 PM - 5:00 PM",
                start_date="2026-01-16",
                end_date="2026-06-30",
                max_participants=15,
                level="All Levels",
                sponsors=["Fine Arts Department"]
            ),
            Activity(
                name="Drama Club",
                description="Act, direct, and produce plays and performances",
                venue="Auditorium",
                schedule="Mondays and Wednesdays, 4:00 PM - 5:30 PM",
                start_date="2026-01-13",
                end_date="2026-05-31",
                max_participants=20,
                level="All Levels",
                sponsors=["Performing Arts Department"]
            ),
            Activity(
                name="Math Club",
                description="Solve challenging problems and participate in math competitions",
                venue="Room 101",
                schedule="Tuesdays, 3:30 PM - 4:30 PM",
                start_date="2026-01-14",
                end_date="2026-06-30",
                max_participants=10,
                level="Advanced",
                sponsors=["Mathematics Department"]
            ),
            Activity(
                name="Debate Team",
                description="Develop public speaking and argumentation skills",
                venue="Room 301",
                schedule="Fridays, 4:00 PM - 5:30 PM",
                start_date="2026-01-17",
                end_date="2026-06-30",
                max_participants=12,
                level="Competitive",
                sponsors=["English Department"]
            ),
        ]
        
        db.add_all(initial_activities)
        db.commit()
        
        # Create initial students
        initial_students = [
            Student(
                student_id="S001",
                name="Michael Johnson",
                email="michael@mergington.edu",
                phone="555-0101",
                semester="Spring 2026",
                gender="Male",
                guardian_name="Robert Johnson",
                college_name="Science"
            ),
            Student(
                student_id="S002",
                name="Emma Williams",
                email="emma@mergington.edu",
                phone="555-0102",
                semester="Spring 2026",
                gender="Female",
                guardian_name="Linda Williams",
                college_name="Technology"
            ),
            Student(
                student_id="S003",
                name="John Davis",
                email="john@mergington.edu",
                phone="555-0103",
                semester="Spring 2026",
                gender="Male",
                guardian_name="James Davis",
                college_name="Sports"
            ),
        ]
        
        db.add_all(initial_students)
        db.commit()
        
        # Add initial participants
        initial_participants = [
            Participant(activity_name="Chess Club", email="michael@mergington.edu"),
            Participant(activity_name="Chess Club", email="daniel@mergington.edu"),
            Participant(activity_name="Programming Class", email="emma@mergington.edu"),
            Participant(activity_name="Programming Class", email="sophia@mergington.edu"),
            Participant(activity_name="Gym Class", email="john@mergington.edu"),
            Participant(activity_name="Gym Class", email="olivia@mergington.edu"),
        ]
        
        db.add_all(initial_participants)
        db.commit()
        
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


def get_db():
    """Dependency injection for database sessions"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
