import datetime
import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
import sys
import os
import bcrypt

# Add parent directory to path to import seed_db
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(root_dir)
# Add app directory to path to import models (avoiding app.py conflict)
sys.path.append(os.path.join(root_dir, 'app'))

from app.models.models import Base, Attendance, Module
from repositories.attendance_repo import AttendanceRepo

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
    assert result[0] == 1  # Module_ID
    assert result[1] == 1  # Student_ID
    assert result[2] == 2  # SessionsCount
    assert result[3] == 4  # MaxWeek
    assert result[4] == 2  # SessionsPerWeek