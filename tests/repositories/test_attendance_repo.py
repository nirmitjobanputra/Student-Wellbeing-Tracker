from types import SimpleNamespace
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
import sys
import os
import pytest

# Add parent directory to path to import seed_db
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(root_dir)
# Add app directory to path to import models (avoiding app.py conflict)
sys.path.append(os.path.join(root_dir, 'app'))

from app.models.models import Base, Attendance, Module
from app.repositories.attendance_repo import AttendanceRepo

@pytest.fixture
def test_db_session():
    # Use in-memory SQLite database for testing - this is used for SQLAlchemy to specify to use 
    # SQLite driver and create database in RAM rather than writing it onto the disk.
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()

# ============================================================================
def test_get_all_attendance_data_join_module(test_db_session):
    # Arrange: prepare test data
    at1 = Attendance(Attendance_ID=1, Module_ID=1, Student_ID=1, Week=1, SessionsAttended=0)
    at2 = Attendance(Attendance_ID=2, Module_ID=1, Student_ID=1, Week=2, SessionsAttended=1)
    at3 = Attendance(Attendance_ID=3, Module_ID=1, Student_ID=1, Week=3, SessionsAttended=0)
    at4 = Attendance(Attendance_ID=4, Module_ID=1, Student_ID=1, Week=4, SessionsAttended=1)
    mod1 = Module(Module_ID=1, Course_ID=1, Name="Module1", Weeks=4, SessionsPerWeek=2)
    # Add data to session
    test_db_session.add_all([at1, at2, at3, at4, mod1])
    test_db_session.commit()
    repo = AttendanceRepo(test_db_session)
    # Act
    result = repo.get_all_attendance_data_join_module()
    # Assert
    # Verify that Module_ID, Total Sessions, max Week are correct
    assert result is not None
    assert len(result) == 1
    assert result[0].Module_ID == 1
    assert result[0].SessionsCount == 2  # 4 weeks * 2 sessions per week
    assert result[0].MaxWeek == 4


def test_compute_student_total_sessions(test_db_session):
    # ---- Arrange ----
    # Create sample modules (SessionsPerWeek, Weeks)
    module1 = Module(Module_ID=1, Course_ID=1, Name="Math", Weeks=4, SessionsPerWeek=2)
    module2 = Module(Module_ID=2, Course_ID=1, Name="Physics", Weeks=3, SessionsPerWeek=1)

    test_db_session.add(module1)
    test_db_session.add(module2)
    test_db_session.commit()

    # Create attendance data
    attendance_records = [
        # Student 10 → Module 1
        Attendance(Module_ID=1, Student_ID=10, Week=1, SessionsAttended=1),
        Attendance(Module_ID=1, Student_ID=10, Week=2, SessionsAttended=2),
        Attendance(Module_ID=1, Student_ID=10, Week=3, SessionsAttended=2),

        # Student 10 → Module 2
        Attendance(Module_ID=2, Student_ID=10, Week=1, SessionsAttended=1),

        # Student 20 → Module 1
        Attendance(Module_ID=1, Student_ID=20, Week=1, SessionsAttended=1),
        Attendance(Module_ID=1, Student_ID=20, Week=2, SessionsAttended=2),
    ]

    test_db_session.add_all(attendance_records)
    test_db_session.commit()

    repo = AttendanceRepo(test_db_session)

    # ---- Act ----
    results = repo.compute_student_total_sessions()

    # Convert list → dict for easy validation
    result_dict = {r.Student_ID: r for r in results}

    # ---- Assert ----
    # Validate type
    assert isinstance(results, list)
    assert all(isinstance(r, SimpleNamespace) for r in results)

    s10 = result_dict[10]
    assert s10.TotalAttended == 6
    assert s10.TotalSessions == 11

    s20 = result_dict[20]
    assert s20.TotalAttended == 3
    assert s20.TotalSessions == 8

    # total number of students
    assert len(results) == 2