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

from app.models.models import Base, AssignmentSubmission
from repositories.assignmentsubmission_repo import AssignmentSubmissionRepo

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
def test_get_all_students_grades_with_score_below(test_db_session):
    # Arrange: prepare test data
    as1 = AssignmentSubmission(AssignmentSubmission_ID=1, Assignment_ID=1, Student_ID=1, SubmittedTime=datetime.datetime.now(), GradePercentage=40)
    as2 = AssignmentSubmission(AssignmentSubmission_ID=2, Assignment_ID=1, Student_ID=2, SubmittedTime=datetime.datetime.now(), GradePercentage=90)
    as3 = AssignmentSubmission(AssignmentSubmission_ID=3, Assignment_ID=2, Student_ID=1, SubmittedTime=datetime.datetime.now(), GradePercentage=32)
    as4 = AssignmentSubmission(AssignmentSubmission_ID=4, Assignment_ID=2, Student_ID=2, SubmittedTime=datetime.datetime.now(), GradePercentage=80)
    # Add data to session
    test_db_session.add_all([as1, as2, as3, as4])
    test_db_session.commit()
    repo = AssignmentSubmissionRepo(test_db_session)
    # Act
    result = repo.get_all_students_grades_with_score_below(50)
    # Assert
    # Verify that Module_ID, Total Sessions, max Week are correct
    assert result is not None
    assert len(result) == 2  # Two records with grade under 50
    assert result[0][0] == 1  # Student_ID of the first record
    assert result[0][1] == 1  # Assignment_ID of the first record
    assert type(result[0][2]) == datetime.datetime  # SubmittedTime type check
    assert type(result[0][3]) == float  # GradePercentage type check
    assert result[0][3] == 40  # GradePercentage of the first record