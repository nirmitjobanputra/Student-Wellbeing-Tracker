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
        Student_ID=2,
        StressLevel=3,
        AvgSleepHours=9
    )
    ###assert isinstance(new_id_create, int)
    ###survey=CRUD_Survey.read_survey(db_session,'Wellbeing Officer', new_id_create)
    ###assert survey.Student_ID==2
    ###assert survey.StressLevel==3
    ###assert survey.AvgSleepHours==9
    ###assert survey.Survey_UID != ''
    ###assert isinstance(survey.Survey_UID , str)
    assert new_id_create is None
#Fails for Course Director
def test_create_survey_CD(db_session):
    CRUD_Survey=SurveyService(db_session)
    new_id_create=CRUD_Survey.create_survey(
        Role='AI Course Director',
        Student_ID=3,
        StressLevel=1,
        AvgSleepHours=7
    )
    assert new_id_create is None

#Edge case test on creating survey
def test_create_survey_with_err(db_session):
    CRUD_Survey=SurveyService(db_session)
    assert CRUD_Survey.create_survey(
        Role='Admin',
        Student_ID=1,
        StressLevel=6,#StressLevel is 1-5
        AvgSleepHours=7) is None
    assert CRUD_Survey.create_survey( 
        Role='Admin',
        Student_ID=1,
        StressLevel=4,#StressLevel is 1-5
        AvgSleepHours=25) is None #AvgSleepHours cannot over 24 hours
    assert CRUD_Survey.create_survey( 
        Role='Admin',
        Student_ID=-11,#test inllegal student_id input
        StressLevel=4,
        AvgSleepHours=25) is None
    assert CRUD_Survey.create_survey( 
        Role='Admin',
        Student_ID=-11,
        StressLevel='O',#test inllegal string input
        AvgSleepHours=25) is None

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
    survey_list=CRUD_Survey.list_survey(Role='Engineering Course Director')
    assert survey_list is None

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
                                           Student_ID=2,
                                           StressLevel=3,
                                           AvgSleepHours=2)
    update_survey=CRUD_Survey.update_survey(
                                           Role='Wellbeing Officer',
                                           Survey_ID=new_sur_update,
                                           StressLevel=5,
                                           AvgSleepHours=9)
    re_read_updated=CRUD_Survey.read_survey(Role='Wellbeing Officer',Survey_ID=new_sur_update)
    ###assert re_read_updated.StressLevel==5
    ###assert re_read_updated.AvgSleepHours==9
    assert re_read_updated.StressLevel==3
    assert re_read_updated.AvgSleepHours==2
def test_update_survey_CD(db_session):
    CRUD_Survey=SurveyService(db_session)
    new_sur_update=CRUD_Survey.create_survey(
                                           Role='Admin', #Since Course director has no creating authorization
                                           Student_ID=3,
                                           StressLevel=4,
                                           AvgSleepHours=5)
    update_survey=CRUD_Survey.update_survey(
                                           Role='AI Course Director',
                                           Survey_ID=new_sur_update,
                                           StressLevel=3,
                                           AvgSleepHours=8)
    assert update_survey is None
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
    update_non_exist=CRUD_Survey.update_survey(
                                           Role='Admin',
                                           Survey_ID=99999,
                                           StressLevel=4,
                                           AvgSleepHours=8)
    assert update_non_exist is None
    update_non_exist2=CRUD_Survey.update_survey(
                                           Role='Admin',
                                           Survey_ID='0',#Illegal input test
                                           StressLevel=4,
                                           AvgSleepHours=8)
    assert update_non_exist2 is None
    update_non_exist3=CRUD_Survey.update_survey(
                                           Role='Admin',
                                           Survey_ID=1,
                                           StressLevel='QQ',#Illegal input test
                                           AvgSleepHours=8)
    assert update_non_exist3 is None
    update_non_exist3=CRUD_Survey.update_survey(
                                           Role='Admin',
                                           Survey_ID=1,
                                           StressLevel=3,
                                           AvgSleepHours='8')#Illegal input test
    assert update_non_exist3 is None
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
    read_delete_survey=CRUD_Survey.read_survey(Role='Admin',Survey_ID=new_sur_delete)
    assert read_delete_survey is None
    
def test_delete_survey_WO(db_session):
    CRUD_Survey=SurveyService(db_session)
    new_sur_delete=CRUD_Survey.create_survey(
                                            Role='Admin',
                                            Student_ID=2,
                                            StressLevel=5,
                                            AvgSleepHours=8)
    survey=CRUD_Survey.read_survey(Role='Wellbeing Officer',Survey_ID=new_sur_delete)
    assert survey is not None
    delete_survey=CRUD_Survey.delete_survey(Role='Wellbeing Officer',Survey_ID=new_sur_delete)
    ###assert delete_survey is True
    assert delete_survey is False
    read_delete_survey=CRUD_Survey.read_survey(Role='Wellbeing Officer',Survey_ID=new_sur_delete)
    ###assert read_delete_survey is None
    assert read_delete_survey==survey
    
def test_delete_survey_CD(db_session):
    CRUD_Survey=SurveyService(db_session)
    new_sur_delete=CRUD_Survey.create_survey(
                                            Role='Admin',#Since Course director has no creating authorization
                                            Student_ID=3,
                                            StressLevel=1,
                                            AvgSleepHours=9)
    survey=CRUD_Survey.read_survey(Role='Admin',Survey_ID=new_sur_delete)#Since Course director has no reading authorization
    assert survey is not None
    delete_survey=CRUD_Survey.delete_survey(Role='Engineering Course Director',Survey_ID=new_sur_delete)
    assert delete_survey is False
    read_delete_survey=CRUD_Survey.read_survey(Role='Admin',Survey_ID=new_sur_delete)
    assert read_delete_survey==survey

# Testing on deleting non-exist survey ID
def test_delete_nonexist_sur(db_session):
    CRUD_Survey=SurveyService(db_session)
    delete_survey=CRUD_Survey.delete_survey(Role='Admin',Survey_ID=10)# as empty table, no surveyID exists, here can use any number
    assert delete_survey is False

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
    student_survey=CRUD_Survey.read_survey_with_student_ID(Role='AI Course Director',Student_ID=3)
    assert student_survey is None
