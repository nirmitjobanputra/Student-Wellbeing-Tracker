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

from app.models.models import Base, Role, Student, User, StudentCourse, Course
from seed_db import seed_data, TEST_CREDENTIALS
from app.repositories.students_repo import StudentsRepo
from app.repositories.course_repo import CourseRepo
from app.repositories.studentcourse_repo import StudentCourseRepo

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
def test_get_student_full_name_and_coursename_by_id(test_db_session):
    # Arrange: prepare test data
    student = Student(ID=1, First_Name="Alice", Last_Name="Smith")
    student_course = StudentCourse(ID=1, Student_ID=1, Course_ID=1)
    course = Course(ID=1, Course_Name="Mathematics")
    test_db_session.add(student, student_course, course)
    test_db_session.commit()
    repo = StudentsRepo(test_db_session)

    # Act：execute the method to be tested
    result = repo.get_student_full_name_and_coursename_by_id(1)

    # Assert：verify the result
    assert result is not None
    assert result[0] == "Alice"       # First_Name
    assert result[1] == "Smith"       # Last_Name
    assert result[2] == "Mathematics" # Course_Name

# ============================================================================
def test_get_student_not_exist(test_db_session):
    # test for a student ID that does not exist
    repo = StudentsRepo(test_db_session)
    result = repo.get_student_full_name_and_coursename_by_id(999)
    assert result is None

# ============================================================================
# Test for negative student ID
def test_get_student_negative_id(test_db_session):
    repo = StudentsRepo(test_db_session)
    result = repo.get_student_full_name_and_coursename_by_id(-1)
    assert result is None

# ============================================================================
# Test for zero student ID
def test_get_student_zero_id(test_db_session):
    repo = StudentsRepo(test_db_session)
    result = repo.get_student_full_name_and_coursename_by_id(0)
    assert result is None