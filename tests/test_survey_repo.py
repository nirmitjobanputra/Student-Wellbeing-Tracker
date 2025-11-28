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

from app.models.models import Base, Survey
from app.repositories.survey_repo import SurveyRepo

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
def test_get_all_survey_info_by_student_id(test_db_session):
    # Arrange: prepare test data
    s1 = Survey(Survey_ID=1, Student_ID=1, Date=datetime.datetime(2023, 1, 1), StressLevel=4, AvgSleepHours=6)
    s2 = Survey(Survey_ID=2, Student_ID=1, Date=datetime.datetime(2023, 1, 2), StressLevel=5, AvgSleepHours=7)
    s3 = Survey(Survey_ID=3, Student_ID=1, Date=datetime.datetime(2023, 1, 3), StressLevel=3, AvgSleepHours=8)
    s4 = Survey(Survey_ID=4, Student_ID=1, Date=datetime.datetime(2023, 1, 4), StressLevel=2, AvgSleepHours=5)
    # Add data to session
    test_db_session.add_all([s1, s2, s3, s4])
    test_db_session.commit()
    repo = SurveyRepo(test_db_session)
    # Act
    result = repo.get_all_survey_info_by_student_id(1)

    # Assert
    # Verify that only the 3 most recent surveys are returned
    assert len(result) == 3
    assert [s.Survey_ID for s in result] == [4, 3, 2]  # IDs should be in order of most recent

# ============================================================================
# Test for less than three surveys
def test_get_survey_less_than_three(test_db_session):
        # Arrange: prepare test data
    s1 = Survey(Survey_ID=1, Student_ID=1, Date=datetime.datetime(2023, 1, 1), StressLevel=4, AvgSleepHours=6)
    s2 = Survey(Survey_ID=2, Student_ID=1, Date=datetime.datetime(2023, 1, 2), StressLevel=5, AvgSleepHours=7)
    
    # Add data to session
    test_db_session.add_all([s1, s2])
    test_db_session.commit()
    repo = SurveyRepo(test_db_session)
    # Act
    result = repo.get_all_survey_info_by_student_id(1)

    # Assert
    # Verify that only the 3 most recent surveys are returned
    assert len(result) == 2
    assert [s.Survey_ID for s in result] == [2, 1]  # IDs should be in order of most recent

# ============================================================================
# Test for no survey data
def test_get_survey_no_data(test_db_session):
    repo = SurveyRepo(test_db_session)
    result = repo.get_all_survey_info_by_student_id(-1)
    assert result == []

# ============================================================================
# Test for zero student ID
def test_get_survey_filter_by_student_id(test_db_session):
    s1 = Survey(Survey_ID=1, Student_ID=1, Date=datetime.datetime(2023, 1, 1), StressLevel=4, AvgSleepHours=6)
    s2 = Survey(Survey_ID=2, Student_ID=2, Date=datetime.datetime(2023, 1, 2), StressLevel=5, AvgSleepHours=7)

    test_db_session.add_all([s1, s2])
    test_db_session.commit()

    repo = SurveyRepo(test_db_session)
    result = repo.get_all_survey_info_by_student_id(1)
    assert len(result) == 1
    