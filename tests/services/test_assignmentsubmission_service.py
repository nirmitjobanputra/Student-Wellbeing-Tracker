import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import sys
import os
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.append(project_root)
app_dir = os.path.join(project_root, "app")
if app_dir not in sys.path:
    sys.path.append(app_dir)

from app.models.models import Base, AssignmentSubmission
from app.services.assignmentsubmission_service import AssignmentSubmissionService

@pytest.fixture
def db_session():
    # Use in-memory SQLite database for testing - this is used for SQLAlchemy to specify to use 
    # SQLite driver and create database in RAM rather than writing it onto the disk.
    ### Totally empty, with defined structure
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()

def test_create_assignmentsubmission_admin(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    new_id_create=CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=2,
        SubmittedTime=datetime(2025, 1, 15, 14, 30, 0),
        GradePercentage=90.0
    )
    assert isinstance(new_id_create, int)
    assignmentsub=CRUD_AssignmentSubmission.read_assignmentsubmission('Admin',new_id_create)
    assert assignmentsub.Assignment_ID==1
    assert assignmentsub.Student_ID==2
    assert assignmentsub.SubmittedTime==datetime(2025, 1, 15, 14, 30, 0)
    assert assignmentsub.AssignmentSubmission_UID != ''
    assert isinstance(assignmentsub.AssignmentSubmission_UID , str)

def test_create_assignmentsubmission_CD(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    new_id_create=CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='AI Course Director',
        Assignment_ID=1,
        Student_ID=2,
        SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
        GradePercentage=90.0
    )
    assert isinstance(new_id_create, int)
    assignmentsub=CRUD_AssignmentSubmission.read_assignmentsubmission('AI Course Director',new_id_create)
    assert assignmentsub.Assignment_ID==1
    assert assignmentsub.Student_ID==2
    assert assignmentsub.SubmittedTime==datetime(2025, 1, 15, 14, 0, 0)
    assert assignmentsub.AssignmentSubmission_UID != ''
    assert isinstance(assignmentsub.AssignmentSubmission_UID , str)

#Not authorized to Wellbeing Officer
def test_create_assignmentsubmission_WO(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    with pytest.raises(PermissionError):
        CRUD_AssignmentSubmission.create_assignmentsubmission(
            Role='Wellbeing Officer',
            Assignment_ID=1,
            Student_ID=2,
            SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
            GradePercentage=90.0
        )

def test_create_assignmentsubmission_err(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.create_assignmentsubmission(
            Role='Admin',
            Assignment_ID=None, #Empty/wrongtype
            Student_ID=2,
            SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
            GradePercentage=90.0
        )
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.create_assignmentsubmission(
            Role='Admin',
            Assignment_ID=1, 
            Student_ID=None,#Empty/wrongtype
            SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
            GradePercentage=90.0
        )
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.create_assignmentsubmission(
            Role='Admin',
            Assignment_ID=1, 
            Student_ID=2,
            SubmittedTime=None,#Empty/wrongtype
            GradePercentage=90.0
        )
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.create_assignmentsubmission(
            Role='Admin',
            Assignment_ID=1, 
            Student_ID=2,
            SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
            GradePercentage=None#Empty/wrongtype
        )
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.create_assignmentsubmission(
            Role='Admin',
            Assignment_ID=-1, #negative
            Student_ID=2,
            SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
            GradePercentage=90.1
        )
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.create_assignmentsubmission(
            Role='Admin',
            Assignment_ID=1,
            Student_ID=-2, #negative
            SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
            GradePercentage=90.1
        )
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.create_assignmentsubmission(
            Role='Admin',
            Assignment_ID=1,
            Student_ID=2,
            SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
            GradePercentage=-90.1#Negative
        )
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.create_assignmentsubmission(
            Role='Admin',
            Assignment_ID=1,
            Student_ID=2,
            SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
            GradePercentage=190.1#Out of range(0-100)
        )

def test_list_assignmentsubmission_admin(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=3,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=2,
        SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
        GradePercentage=90.9
    )
    assignmentsub_list=CRUD_AssignmentSubmission.list_assignmentsubmission(Role='Admin')
    assert len(assignmentsub_list)==2

def test_list_assignmentsubmission_CD(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=3,
        SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
        GradePercentage=90.9
    )
    assignmentsub_list=CRUD_AssignmentSubmission.list_assignmentsubmission(Role='Engineering Course Director')
    assert len(assignmentsub_list)==2

def test_list_assignmentsubmission_WO(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=3,
        SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
        GradePercentage=90.9
    )
    with pytest.raises(PermissionError):
        CRUD_AssignmentSubmission.list_assignmentsubmission(Role='Wellbeing Officer')

def test_read_assignmentsubmission_by_assignment_Admin(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=3,
        SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
        GradePercentage=90.9
    )
    assignmentsub_list=CRUD_AssignmentSubmission.read_assignmentsubmission_by_assignment(Role='Admin', Assignment_ID=2)
    assert len(assignmentsub_list)==2

def test_read_assignmentsubmission_by_assignment_CD(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=3,
        SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
        GradePercentage=90.9
    )
    assignmentsub_list=CRUD_AssignmentSubmission.read_assignmentsubmission_by_assignment(Role='AI Course Director',Assignment_ID=2)
    assert len(assignmentsub_list)==2

def test_read_assignmentsubmission_by_assignment_WO(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=3,
        SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
        GradePercentage=90.9
    )
    with pytest.raises(PermissionError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_by_assignment(Role='Wellbeing Officer',Assignment_ID=2)

def test_read_assignmentsubmission_by_student_Admin(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
        GradePercentage=90.9
    )
    assignmentsub_list=CRUD_AssignmentSubmission.read_assignmentsubmission_by_student(Role='Admin',Student_ID=5)
    assert len(assignmentsub_list)==2

def test_read_assignmentsubmission_by_student_CD(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
        GradePercentage=90.9
    )
    assignmentsub_list=CRUD_AssignmentSubmission.read_assignmentsubmission_by_student(Role='AI Course Director',Student_ID=5)
    assert len(assignmentsub_list)==2

def test_read_assignmentsubmission_by_student_WO(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
        GradePercentage=90.9
    )
    with pytest.raises(PermissionError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_by_student(Role='Wellbeing Officer',Student_ID=5)

def test_read_assignmentsubmission_by_submission_Admin(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=4,
        SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
        GradePercentage=90.9
    )
    assignmentsub_list=CRUD_AssignmentSubmission.read_assignmentsubmission_by_submission(Role='Admin',SubmittedTime=datetime(2025, 1, 15, 14, 0, 0))
    assert len(assignmentsub_list)==2

def test_read_assignmentsubmission_by_submission_CD(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=4,
        SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
        GradePercentage=90.9
    )
    assignmentsub_list=CRUD_AssignmentSubmission.read_assignmentsubmission_by_submission(Role='AI Course Director',SubmittedTime=datetime(2025, 1, 15, 14, 0, 0))
    assert len(assignmentsub_list)==2

def test_read_assignmentsubmission_by_submission_WO(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=4,
        SubmittedTime=datetime(2025, 1, 15, 14, 0, 0),
        GradePercentage=90.9
    )
    with pytest.raises(PermissionError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_by_submission(Role='Wellbeing Officer',SubmittedTime=datetime(2025, 1, 15, 14, 0, 0))

def test_read_assignmentsubmission_before_submission_Admin(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 14, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=4,
        SubmittedTime=datetime(2025, 1, 14, 14, 0, 0),
        GradePercentage=90.9
    )
    assignmentsub_list=CRUD_AssignmentSubmission.read_assignmentsubmission_before_submission(Role='Admin',SubmittedTime=datetime(2025, 1, 15, 14, 0, 0))
    assert len(assignmentsub_list)==2

def test_read_assignmentsubmission_before_submission_CD(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=4,
        SubmittedTime=datetime(2025, 1, 14, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 14, 14, 0, 0),
        GradePercentage=90.9
    )
    assignmentsub_list=CRUD_AssignmentSubmission.read_assignmentsubmission_before_submission(Role='AI Course Director',SubmittedTime=datetime(2025, 1, 15, 14, 0, 0))
    assert len(assignmentsub_list)==2

def test_read_assignmentsubmission_before_submission_WO(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 14, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=4,
        SubmittedTime=datetime(2025, 1, 14, 14, 0, 0),
        GradePercentage=90.9
    )
    with pytest.raises(PermissionError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_before_submission(Role='Wellbeing Officer',SubmittedTime=datetime(2025, 1, 15, 14, 0, 0))

def test_read_assignmentsubmission_after_submission_Admin(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=4,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=90.9
    )
    assignmentsub_list=CRUD_AssignmentSubmission.read_assignmentsubmission_after_submission(Role='Admin',SubmittedTime=datetime(2025, 1, 15, 14, 0, 0))
    assert len(assignmentsub_list)==2

def test_read_assignmentsubmission_after_submission_CD(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=4,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=90.9
    )
    assignmentsub_list=CRUD_AssignmentSubmission.read_assignmentsubmission_after_submission(Role='AI Course Director',SubmittedTime=datetime(2025, 1, 15, 14, 0, 0))
    assert len(assignmentsub_list)==2

def test_read_assignmentsubmission_after_submission_WO(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=4,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=90.9
    )
    with pytest.raises(PermissionError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_after_submission(Role='Wellbeing Officer',SubmittedTime=datetime(2025, 1, 15, 14, 0, 0))

def test_read_assignmentsubmission_by_grade_Admin(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=4,
        SubmittedTime=datetime(2025, 1, 14, 14, 0, 0),
        GradePercentage=90.0
    )
    assignmentsub_list=CRUD_AssignmentSubmission.read_assignmentsubmission_by_grade(Role='Admin',GradePercentage=90.0)
    assert len(assignmentsub_list)==2

def test_read_assignmentsubmission_by_grade_CD(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=4,
        SubmittedTime=datetime(2025, 1, 14, 14, 0, 0),
        GradePercentage=90.0
    )
    assignmentsub_list=CRUD_AssignmentSubmission.read_assignmentsubmission_by_grade(Role='Engineering Course Director',GradePercentage=90.0)
    assert len(assignmentsub_list)==2

def test_read_assignmentsubmission_by_grade_WO(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=90.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=4,
        SubmittedTime=datetime(2025, 1, 14, 14, 0, 0),
        GradePercentage=90.0
    )
    with pytest.raises(PermissionError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_by_grade(Role='Wellbeing Officer',GradePercentage=90.0)
    

def test_read_assignmentsubmission_lower_grade_Admin(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=80.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=4,
        SubmittedTime=datetime(2025, 1, 14, 14, 0, 0),
        GradePercentage=20.0
    )
    assignmentsub_list=CRUD_AssignmentSubmission.read_assignmentsubmission_lower_grade(Role='Admin',GradePercentage=90.0)
    assert len(assignmentsub_list)==2

def test_read_assignmentsubmission_lower_grade_CD(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=80.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=4,
        SubmittedTime=datetime(2025, 1, 14, 14, 0, 0),
        GradePercentage=20.0
    )
    assignmentsub_list=CRUD_AssignmentSubmission.read_assignmentsubmission_lower_grade(Role='AI Course Director',GradePercentage=90.0)
    assert len(assignmentsub_list)==2
    
def test_read_assignmentsubmission_lower_grade_WO(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=80.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=4,
        SubmittedTime=datetime(2025, 1, 14, 14, 0, 0),
        GradePercentage=20.0
    )
    with pytest.raises(PermissionError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_lower_grade(Role='Wellbeing Officer',GradePercentage=90.0)

def test_read_assignmentsubmission_higher_grade_Admin(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=92.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=4,
        SubmittedTime=datetime(2025, 1, 14, 14, 0, 0),
        GradePercentage=95.0
    )
    assignmentsub_list=CRUD_AssignmentSubmission.read_assignmentsubmission_higher_grade(Role='Admin',GradePercentage=90.0)
    assert len(assignmentsub_list)==2

def test_read_assignmentsubmission_higher_grade_CD(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=93.0
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=4,
        SubmittedTime=datetime(2025, 1, 14, 14, 0, 0),
        GradePercentage=94.0
    )
    assignmentsub_list=CRUD_AssignmentSubmission.read_assignmentsubmission_higher_grade(Role='AI Course Director',GradePercentage=90.0)
    assert len(assignmentsub_list)==2
    
def test_read_assignmentsubmission_higher_grade_WO(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=99
    )
    CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=2,
        Student_ID=4,
        SubmittedTime=datetime(2025, 1, 14, 14, 0, 0),
        GradePercentage=98
    )
    with pytest.raises(PermissionError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_higher_grade(Role='Wellbeing Officer',GradePercentage=90.0)

def test_read_assignmentsubmission_err(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    assert db_session.query(AssignmentSubmission).count()==0
    err=CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=93.0
    )
    with pytest.raises(PermissionError):
        CRUD_AssignmentSubmission.read_assignmentsubmission('Wellbeing Officer',err)
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.read_assignmentsubmission('Admin',-1)
    with pytest.raises(LookupError):
        CRUD_AssignmentSubmission.read_assignmentsubmission('Admin',100)
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_by_assignment('Admin',-1)
    with pytest.raises(LookupError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_by_assignment('Admin',100)
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_by_student('Admin',-1)
    with pytest.raises(LookupError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_by_student('Admin',100)
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_by_submission('Admin',-1)
    with pytest.raises(LookupError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_by_submission('Admin',datetime(2025, 1, 17, 14, 0, 0))
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_before_submission('Admin',-1)
    with pytest.raises(LookupError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_before_submission('Admin',datetime(2025, 1, 13, 14, 0, 0))
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_after_submission('Admin',-1)
    with pytest.raises(LookupError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_after_submission('Admin',datetime(2025, 1, 17, 14, 0, 0))
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_by_grade('Admin',-1)
    with pytest.raises(LookupError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_by_grade('Admin',90.0)
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_lower_grade('Admin',-1)
    with pytest.raises(LookupError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_lower_grade('Admin',88.0)
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_higher_grade('Admin',-1)
    with pytest.raises(LookupError):
        CRUD_AssignmentSubmission.read_assignmentsubmission_higher_grade('Admin',98)

def test_update_assignmentsubmission_admin(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    new_assignsub_create=CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=92.0
    )
    new_assignsub_update=CRUD_AssignmentSubmission.update_assignmentsubmission(
        Role='Admin',
        AssignmentSubmission_ID=new_assignsub_create,
        Assignment_ID=2,
        Student_ID=3,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=88
    )
    re_read_updated=CRUD_AssignmentSubmission.read_assignmentsubmission(Role='Admin',  AssignmentSubmission_ID=new_assignsub_update)
    assert re_read_updated.Assignment_ID==2
    assert re_read_updated.Student_ID==3
    assert re_read_updated.SubmittedTime==datetime(2025, 1, 16, 14, 0, 0)
    assert re_read_updated.GradePercentage==88

def test_update_assignmentsubmission_CD(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    new_assignsub_create=CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=92.0
    )
    new_assignsub_update=CRUD_AssignmentSubmission.update_assignmentsubmission(
        Role='AI Course Director',
        AssignmentSubmission_ID=new_assignsub_create,
        Assignment_ID=2,
        Student_ID=3,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=88
    )
    re_read_updated=CRUD_AssignmentSubmission.read_assignmentsubmission(Role='Admin',AssignmentSubmission_ID= new_assignsub_update)
    assert re_read_updated.Assignment_ID==2
    assert re_read_updated.Student_ID==3
    assert re_read_updated.SubmittedTime==datetime(2025, 1, 16, 14, 0, 0)
    assert re_read_updated.GradePercentage==88

def test_update_assignmentsubmission_WO(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    new_assignsub_create=CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=92.0
    )
    with pytest.raises(PermissionError):
        CRUD_AssignmentSubmission.update_assignmentsubmission(
            Role='Wellbeing Officer',
            AssignmentSubmission_ID=new_assignsub_create,
            Assignment_ID=2,
            Student_ID=3,
            SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
            GradePercentage=88
        )

def test_update_assignmentsubmission_err(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    new_assignsub_create=CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=92.0
    )
    with pytest.raises(LookupError):
        CRUD_AssignmentSubmission.update_assignmentsubmission(
            Role='Admin',
            AssignmentSubmission_ID=10000,
            Assignment_ID=2,
            Student_ID=3,
            SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
            GradePercentage=88
        )
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.update_assignmentsubmission(
            Role='Admin',
            AssignmentSubmission_ID=new_assignsub_create,
            Assignment_ID=None,
            Student_ID=3,
            SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
            GradePercentage=88
        )
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.update_assignmentsubmission(
            Role='Admin',
            AssignmentSubmission_ID=new_assignsub_create,
            Assignment_ID=3,
            Student_ID=None,
            SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
            GradePercentage=88
        )
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.update_assignmentsubmission(
            Role='Admin',
            AssignmentSubmission_ID=new_assignsub_create,
            Assignment_ID=3,
            Student_ID=3,
            SubmittedTime=None,
            GradePercentage=88
        )
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.update_assignmentsubmission(
            Role='Admin',
            AssignmentSubmission_ID=new_assignsub_create,
            Assignment_ID=3,
            Student_ID=3,
            SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
            GradePercentage=None
        )
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.update_assignmentsubmission(
            Role='Admin',
            AssignmentSubmission_ID=-20,
            Assignment_ID=3,
            Student_ID=3,
            SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
            GradePercentage=99
        )

def test_delete_assignmentsubmission_admin(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    new_assignsub_create=CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=92.0
    )
    
    assignsub=CRUD_AssignmentSubmission.read_assignmentsubmission(Role='Admin',AssignmentSubmission_ID=new_assignsub_create)
    assert assignsub is not None
    delete_assignsub=CRUD_AssignmentSubmission.delete_assignmentsubmission(Role='Admin', AssignmentSubmission_ID=new_assignsub_create)
    assert delete_assignsub is True
    with pytest.raises(LookupError):
        CRUD_AssignmentSubmission.read_assignmentsubmission(Role='Admin',AssignmentSubmission_ID=new_assignsub_create)

def test_delete_assignmentsubmission_CD(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    new_assignsub_create=CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=92.0
    )
    
    assignsub=CRUD_AssignmentSubmission.read_assignmentsubmission(Role='Admin',AssignmentSubmission_ID=new_assignsub_create)
    assert assignsub is not None
    delete_assignsub=CRUD_AssignmentSubmission.delete_assignmentsubmission(Role='AI Course Director', AssignmentSubmission_ID=new_assignsub_create)
    assert delete_assignsub is True
    with pytest.raises(LookupError):
        CRUD_AssignmentSubmission.read_assignmentsubmission(Role='Admin',AssignmentSubmission_ID=new_assignsub_create)

def test_delete_assignmentsubmission_WO(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    new_assignsub_create=CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=92.0
    )
    
    assignsub=CRUD_AssignmentSubmission.read_assignmentsubmission(Role='Admin',AssignmentSubmission_ID=new_assignsub_create)
    assert assignsub is not None
    with pytest.raises(PermissionError):
        CRUD_AssignmentSubmission.delete_assignmentsubmission(Role='Wellbeing Officer', AssignmentSubmission_ID=new_assignsub_create)
    re_read=CRUD_AssignmentSubmission.read_assignmentsubmission(Role='Admin',AssignmentSubmission_ID=new_assignsub_create)
    assert re_read==assignsub

def test_delete_assignmentsubmission_by_assignment_admin(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    new_assignsub_create=CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=92.0
    )
    delete_count=CRUD_AssignmentSubmission.delete_assignmentsubmission_by_assignment(Role='Admin', Assignment_ID=1)
    assert delete_count==1

def test_delete_assignmentsubmission_by_assignment_CD(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    new_assignsub_create=CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=92.0
    )
    delete_count=CRUD_AssignmentSubmission.delete_assignmentsubmission_by_assignment(Role='AI Course Director', Assignment_ID=1)
    assert delete_count==1

def test_delete_assignmentsubmission_by_assignment_WO(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    new_assignsub_create=CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=92.0
    )
    with pytest.raises(PermissionError):
        CRUD_AssignmentSubmission.delete_assignmentsubmission_by_assignment(Role='Wellbeing Officer', Assignment_ID=1)

def test_delete_assignmentsubmission_err(db_session):
    CRUD_AssignmentSubmission=AssignmentSubmissionService(db_session)
    new_assignsub_create=CRUD_AssignmentSubmission.create_assignmentsubmission(
        Role='Admin',
        Assignment_ID=1,
        Student_ID=5,
        SubmittedTime=datetime(2025, 1, 16, 14, 0, 0),
        GradePercentage=92.0
    )
    with pytest.raises(LookupError):
        CRUD_AssignmentSubmission.delete_assignmentsubmission(Role='Admin', AssignmentSubmission_ID=100)
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.delete_assignmentsubmission(Role='Admin', AssignmentSubmission_ID=None)
    with pytest.raises(LookupError):
        CRUD_AssignmentSubmission.delete_assignmentsubmission_by_assignment(Role='Admin', Assignment_ID=100)
    with pytest.raises(ValueError):
        CRUD_AssignmentSubmission.delete_assignmentsubmission_by_assignment(Role='Admin', Assignment_ID=None)