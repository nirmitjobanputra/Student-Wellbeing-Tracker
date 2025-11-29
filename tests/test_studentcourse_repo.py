import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys
import os
import bcrypt

# Add parent directory to path to import seed_db
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(root_dir)
# Add app directory to path to import models (avoiding app.py conflict)
sys.path.append(os.path.join(root_dir, 'app'))

from app.models.models import Base, StudentCourse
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
def test_get_all(test_db_session):
    # Arrange: prepare test data
    sc1 = StudentCourse(StudentCourse_ID=1, Student_ID=1, Course_ID=1)
    test_db_session.add(sc1)
    test_db_session.commit()
    repo = StudentCourseRepo(test_db_session)

    # Act：execute the method to be tested
    result = repo.get_all()

    # Assert：verify the result
    assert result is not None
    assert result[0].StudentCourse_ID == 1
    assert result[0].Student_ID == 1
    assert result[0].Course_ID == 1