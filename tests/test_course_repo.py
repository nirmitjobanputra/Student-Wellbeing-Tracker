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

from app.models.models import Base, Course
from repositories.course_repo import CourseRepo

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
def test_get_sessions_count_by_course_id(test_db_session):
    # Arrange: prepare test data
    course1 = Course(Course_ID=1, User_ID=1, Weeks=12, SessionsPerWeek=1)
    course2 = Course(Course_ID=2, User_ID=2, Weeks=10, SessionsPerWeek=2)
    # Add data to session
    test_db_session.add_all([course1, course2])
    test_db_session.commit()
    repo = CourseRepo(test_db_session)
    # Act
    result = repo.get_sessions_count_by_course_id(1)

    # Assert
    # Verify that only the 3 most recent surveys are returned
    assert result is not None
    assert result[0] == 12 # Weeks
    assert result[1] == 1  # SessionsPerWeek
    