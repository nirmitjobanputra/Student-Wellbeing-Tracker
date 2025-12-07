import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys
import os
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.append(project_root)
app_dir = os.path.join(project_root, "app")
if app_dir not in sys.path:
    sys.path.append(app_dir)

from app.models.models import Base, Survey
from app.services.survey_service import SurveyService
# Creating memory database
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

#Survey CRUD needs authorization checking. For testing, add 'role' to tests.
#First test creating on different roles, Passes for Admin
def test_create_survey_admin(db_session):
    CRUD_Survey=SurveyService(db_session)
    new_id_create=CRUD_Survey.create_survey(
        Role='Admin',
        Student_ID=1,
        StressLevel=4,
        AvgSleepHours=7
    )
    assert isinstance(new_id_create, int)
    survey=CRUD_Survey.read_survey('Admin',new_id_create)
    assert survey.Student_ID==1
    assert survey.StressLevel==4
    assert survey.AvgSleepHours==7
    assert survey.Survey_UID != ''
    assert isinstance(survey.Survey_UID , str)
    
#Passes for Wellbeing Officers
def test_create_survey_WO(db_session):
    CRUD_Survey=SurveyService(db_session)
    new_id_create=CRUD_Survey.create_survey(
        Role='Wellbeing Officer',
        Student_ID=1,
        StressLevel=4,
        AvgSleepHours=7
    )
    assert isinstance(new_id_create, int)
    survey=CRUD_Survey.read_survey('Wellbeing Officer',new_id_create)
    assert survey.Student_ID==1
    assert survey.StressLevel==4
    assert survey.AvgSleepHours==7
    assert survey.Survey_UID != ''
    assert isinstance(survey.Survey_UID , str)
#Fails for Course Director
def test_create_survey_CD(db_session):
    CRUD_Survey=SurveyService(db_session)
    with pytest.raises(PermissionError):
        CRUD_Survey.create_survey(
            Role='AI Course Director',
            Student_ID=3,
            StressLevel=1,
            AvgSleepHours=7
        )

#Edge case test on creating survey
def test_create_survey_with_err(db_session):
    CRUD_Survey=SurveyService(db_session)
    
    with pytest.raises(ValueError):
        CRUD_Survey.create_survey(
            Role='Admin',
            Student_ID=1,
            StressLevel=6,  # 1-5
            AvgSleepHours=7
        )
    with pytest.raises(ValueError):
        CRUD_Survey.create_survey(
            Role='Admin',
            Student_ID=1,
            StressLevel=4,
            AvgSleepHours=25  #AvgSleepHours cannot over 24
        )

    with pytest.raises(ValueError):
            CRUD_Survey.create_survey(
                Role='Admin',
                Student_ID=-11, #Illegal student id inputed
                StressLevel=4,
                AvgSleepHours=9
            )
    with pytest.raises(ValueError):
            CRUD_Survey.create_survey(
                Role='Admin',
                Student_ID=-11,
                StressLevel='O', #Wrong type of input
                AvgSleepHours=25
            )


# Testing different roles to ask for listing all survey
def test_list_survey_admin(db_session):
    CRUD_Survey=SurveyService(db_session)
    assert db_session.query(Survey).count()==0
    CRUD_Survey.create_survey(Role='Admin',Student_ID=1,StressLevel=1,AvgSleepHours=7)
    CRUD_Survey.create_survey(Role='Admin',Student_ID=2,StressLevel=2,AvgSleepHours=8)
    survey_list=CRUD_Survey.list_survey(Role='Admin')
    assert len(survey_list)==2
    
def test_list_survey_WO(db_session):
    CRUD_Survey=SurveyService(db_session)
    assert db_session.query(Survey).count()==0
    CRUD_Survey.create_survey(Role='Admin',Student_ID=3,StressLevel=3,AvgSleepHours=9)
    CRUD_Survey.create_survey(Role='Admin',Student_ID=8,StressLevel=2,AvgSleepHours=6)
    survey_list=CRUD_Survey.list_survey(Role='Wellbeing Officer')
    assert len(survey_list)==2   
    
def test_list_survey_CD(db_session):
    CRUD_Survey=SurveyService(db_session)
    assert db_session.query(Survey).count()==0
    CRUD_Survey.create_survey(Role='Admin',Student_ID=5,StressLevel=3,AvgSleepHours=9)
    CRUD_Survey.create_survey(Role='Admin',Student_ID=6,StressLevel=2,AvgSleepHours=6)#since course director can not create, use Admin instead
    with pytest.raises(PermissionError):
        CRUD_Survey.list_survey(Role='Engineering Course Director')

# Testing different roles to update
def test_update_survey_admin(db_session):
    CRUD_Survey=SurveyService(db_session)
    new_sur_update=CRUD_Survey.create_survey(
                                           Role='Admin',
                                           Student_ID=1,
                                           StressLevel=3,
                                           AvgSleepHours=2)
    update_survey=CRUD_Survey.update_survey(
                                           Role='Admin',
                                           Survey_ID=new_sur_update,
                                           StressLevel=4,
                                           AvgSleepHours=8)
    re_read_updated=CRUD_Survey.read_survey(Role='Admin',Survey_ID=new_sur_update)
    assert re_read_updated.StressLevel==4
    assert re_read_updated.AvgSleepHours==8
    
def test_update_survey_WO(db_session):
    CRUD_Survey=SurveyService(db_session)
    new_sur_update=CRUD_Survey.create_survey(
                                           Role='Admin',
                                           Student_ID=1,
                                           StressLevel=3,
                                           AvgSleepHours=2)
    update_survey=CRUD_Survey.update_survey(
                                           Role='Admin',
                                           Survey_ID=new_sur_update,
                                           StressLevel=4,
                                           AvgSleepHours=8)
    re_read_updated=CRUD_Survey.read_survey(Role='Wellbeing Officer',Survey_ID=new_sur_update)
    assert re_read_updated.StressLevel==4
    assert re_read_updated.AvgSleepHours==8
    
def test_update_survey_CD(db_session):
    CRUD_Survey=SurveyService(db_session)
    new_sur_update=CRUD_Survey.create_survey(
                                           Role='Admin', #Since Course director has no creating authorization
                                           Student_ID=3,
                                           StressLevel=4,
                                           AvgSleepHours=5)
    with pytest.raises(PermissionError):
        CRUD_Survey.update_survey(
            Role='AI Course Director',
            Survey_ID=new_sur_update,
            StressLevel=3,
            AvgSleepHours=8
        )
    re_read_updated=CRUD_Survey.read_survey(Role='Admin',Survey_ID=new_sur_update)#Course Director has no authorization on reading, using Admin to read, make sure update failed
    assert re_read_updated.StressLevel==4
    assert re_read_updated.AvgSleepHours==5

# Testing illegal update on non-exist survey_id
def test_update_survey_err(db_session):
    CRUD_Survey=SurveyService(db_session)
    new_sur_update=CRUD_Survey.create_survey(
                                           Role='Admin',
                                           Student_ID=1,
                                           StressLevel=3,
                                           AvgSleepHours=2)
    #First create a survey, since the table was empty, test an non-exist survey id
    with pytest.raises(LookupError):
        CRUD_Survey.update_survey(
            Role='Admin',
            Survey_ID=99999,
            StressLevel=4,
            AvgSleepHours=8
        )
    with pytest.raises(ValueError):
        CRUD_Survey.update_survey(
            Role='Admin',
            Survey_ID='0',  # Illegal input
            StressLevel=4,
            AvgSleepHours=8
        )
    with pytest.raises(ValueError):
            CRUD_Survey.update_survey(
                Role='Admin',
                Survey_ID=1,
                StressLevel='QQ',  # Illegal input
                AvgSleepHours=8
            )
    with pytest.raises(ValueError):
        CRUD_Survey.update_survey(
            Role='Admin',
            Survey_ID=1,
            StressLevel=3,
            AvgSleepHours='8'  # Illegal input
        )


# Testing on deleting by different Roles
def test_delete_survey_admin(db_session):
    CRUD_Survey=SurveyService(db_session)
    new_sur_delete=CRUD_Survey.create_survey(
                                            Role='Admin',
                                            Student_ID=1,
                                            StressLevel=3,
                                            AvgSleepHours=2)
    survey=CRUD_Survey.read_survey(Role='Admin',Survey_ID=new_sur_delete)
    assert survey is not None
    delete_survey=CRUD_Survey.delete_survey(Role='Admin',Survey_ID=new_sur_delete)
    assert delete_survey is True
    survey=CRUD_Survey.read_survey(Role='Admin',Survey_ID=new_sur_delete)
    assert survey is None
    
def test_delete_survey_WO(db_session):
    CRUD_Survey=SurveyService(db_session)
    new_sur_delete=CRUD_Survey.create_survey(
                                            Role='Admin',
                                            Student_ID=1,
                                            StressLevel=3,
                                            AvgSleepHours=2)
    survey=CRUD_Survey.read_survey(Role='Admin',Survey_ID=new_sur_delete)
    assert survey is not None
    delete_survey=CRUD_Survey.delete_survey(Role='Wellbeing Officer',Survey_ID=new_sur_delete)
    assert delete_survey is True
    survey=CRUD_Survey.read_survey(Role='Admin',Survey_ID=new_sur_delete)
    assert survey is None
    
def test_delete_survey_CD(db_session):
    CRUD_Survey=SurveyService(db_session)
    new_sur_delete=CRUD_Survey.create_survey(
                                            Role='Admin',#Since Course director has no creating authorization
                                            Student_ID=3,
                                            StressLevel=1,
                                            AvgSleepHours=9)
    survey=CRUD_Survey.read_survey(Role='Admin',Survey_ID=new_sur_delete)#Since Course director has no reading authorization
    assert survey is not None
    with pytest.raises(PermissionError):
        CRUD_Survey.delete_survey(
            Role='Engineering Course Director',
            Survey_ID=new_sur_delete
        )
    read_delete_survey=CRUD_Survey.read_survey(Role='Admin',Survey_ID=new_sur_delete)
    assert read_delete_survey==survey

# Testing on deleting non-exist survey ID
def test_delete_nonexist_sur(db_session):
    CRUD_Survey=SurveyService(db_session)
    with pytest.raises(LookupError):
        CRUD_Survey.delete_survey(Role='Admin', Survey_ID=10)

# Testing on read the survey via given student ID
def test_read_survey_by_student_admin(db_session):
    CRUD_Survey=SurveyService(db_session)
    assert db_session.query(Survey).count()==0
    sur1=CRUD_Survey.create_survey( Role='Admin',Student_ID=1,StressLevel=2,AvgSleepHours=8)
    sur2=CRUD_Survey.create_survey( Role='Admin',Student_ID=1,StressLevel=3,AvgSleepHours=9)
    sur3=CRUD_Survey.create_survey( Role='Admin',Student_ID=1,StressLevel=4,AvgSleepHours=8)
    student_survey=CRUD_Survey.read_survey_with_student_ID(Role='Admin',Student_ID=1)
    assert len(student_survey)==3
    assert all(sur.Student_ID==1 for sur in student_survey)
    
def test_read_survey_by_student_WO(db_session):
    CRUD_Survey=SurveyService(db_session)
    assert db_session.query(Survey).count()==0
    sur1=CRUD_Survey.create_survey(Role= 'Admin',Student_ID=2,StressLevel=2,AvgSleepHours=8)
    sur2=CRUD_Survey.create_survey( Role='Admin',Student_ID=2,StressLevel=3,AvgSleepHours=9)
    sur3=CRUD_Survey.create_survey(Role= 'Admin',Student_ID=2,StressLevel=4,AvgSleepHours=8)
    student_survey=CRUD_Survey.read_survey_with_student_ID(Role='Wellbeing Officer',Student_ID=2)
    assert len(student_survey)==3
    assert all(sur.Student_ID==2 for sur in student_survey)
    
def test_read_survey_by_student_CD(db_session):
    CRUD_Survey=SurveyService(db_session)
    assert db_session.query(Survey).count()==0
    sur1=CRUD_Survey.create_survey( Role='Admin',Student_ID=3,StressLevel=2,AvgSleepHours=8)
    sur2=CRUD_Survey.create_survey(Role='Admin',Student_ID=3,StressLevel=3,AvgSleepHours=9)
    sur3=CRUD_Survey.create_survey( Role='Admin',Student_ID=3,StressLevel=4,AvgSleepHours=8)
    with pytest.raises(PermissionError):
        CRUD_Survey.read_survey_with_student_ID(
            Role='AI Course Director',
            Student_ID=3
        )