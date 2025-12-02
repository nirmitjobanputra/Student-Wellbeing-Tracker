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

from app.models.models import Base, Attendance
from app.services.attendance_service import AttendanceService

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

#Like the student table, anyone have right to CRUD this table.
def test_create_attendance(db_session):
    CRUD_Attendance=AttendanceService(db_session)
    new_attend_create=CRUD_Attendance.create_attendance(
        Module_ID=1,
        Student_ID=2,
        Week=3,
        SessionAttended=2
    )
    assert isinstance(new_attend_create, int)
    attend=CRUD_Attendance.read_attendance(new_attend_create)
    assert attend.Module_ID==1
    assert attend.Student_ID==2
    assert attend.Week==3
    assert attend.SessionAttended==2
    assert attend.Attendance_UID != ''
    assert isinstance(attend.Attendance_UID , str)


def test_create_attendance_err(db_session): #invalid input test
    CRUD_Attendance=AttendanceService(db_session)
    with pytest.raises(ValueError):
        CRUD_Attendance.create_attendance(
        Module_ID=None, #empty input(also wrong type)
        Student_ID=2,
        Week=3,
        SessionAttended=2
    )
    with pytest.raises(ValueError):
        CRUD_Attendance.create_attendance(
        Module_ID=1, 
        Student_ID=None,#empty input(also wrong type)
        Week=3,
        SessionAttended=2
    )
    with pytest.raises(ValueError):
        CRUD_Attendance.create_attendance(
        Module_ID=1, 
        Student_ID=2,
        Week=None,#empty input(also wrong type)
        SessionAttended=3
    )
    with pytest.raises(ValueError):
        CRUD_Attendance.create_attendance(
        Module_ID=1, 
        Student_ID=2,
        Week=3,
        SessionAttended=None #empty input(also wrong type)
    )
    with pytest.raises(ValueError):
        CRUD_Attendance.create_attendance(
        Module_ID=1, 
        Student_ID=2,
        Week=13, #Week should not over 12
        SessionAttended=3 #empty input(also wrong type)
    )
    with pytest.raises(ValueError):
        CRUD_Attendance.create_attendance(
        Module_ID=1, 
        Student_ID=2,
        Week=1, 
        SessionAttended=4 #session every week should not over 3
    )
def test_list_attendance(db_session):
    CRUD_Attendance=AttendanceService(db_session)
    assert db_session.query(Attendance).count()==0
    CRUD_Attendance.create_attendance(Module_ID=1,Student_ID=2,Week=3,SessionAttended=3)
    CRUD_Attendance.create_attendance(Module_ID=2,Student_ID=3,Week=4,SessionAttended=2)
    attendance_list=CRUD_Attendance.list_attendance()
    assert len(attendance_list)==2

def test_read_attendance_by_module(db_session):
    CRUD_Attendance=AttendanceService(db_session)
    assert db_session.query(Attendance).count()==0
    CRUD_Attendance.create_attendance(Module_ID=2,Student_ID=2,Week=3,SessionAttended=3)
    CRUD_Attendance.create_attendance(Module_ID=2,Student_ID=3,Week=4,SessionAttended=2)
    attendance_module=CRUD_Attendance.read_attendance_by_module(Module_ID=2)
    assert len(attendance_module)==2
    assert all(attend.Module_ID==2 for attend in attendance_module)

def test_read_attendance_by_student(db_session):
    CRUD_Attendance=AttendanceService(db_session)
    assert db_session.query(Attendance).count()==0
    CRUD_Attendance.create_attendance(Module_ID=1,Student_ID=2,Week=3,SessionAttended=3)
    CRUD_Attendance.create_attendance(Module_ID=2,Student_ID=2,Week=4,SessionAttended=2)
    attendance_student=CRUD_Attendance.read_attendance_by_student(Student_ID=2)
    assert len(attendance_student)==2
    assert all(attend.Student_ID==2 for attend in attendance_student)

def test_read_attendance_by_week(db_session):
    CRUD_Attendance=AttendanceService(db_session)
    assert db_session.query(Attendance).count()==0
    CRUD_Attendance.create_attendance(Module_ID=1,Student_ID=2,Week=3,SessionAttended=3)
    CRUD_Attendance.create_attendance(Module_ID=1,Student_ID=3,Week=3,SessionAttended=2)
    attendance_week=CRUD_Attendance.read_attendance_by_week(Week=3)
    assert len(attendance_week)==2
    assert all(attend.Week==3 for attend in attendance_week)

def test_read_attendance_err(db_session):
    CRUD_Attendance=AttendanceService(db_session)
    assert db_session.query(Attendance).count()==0
    CRUD_Attendance.create_attendance(Module_ID=2,Student_ID=2,Week=3,SessionAttended=0)
    CRUD_Attendance.create_attendance(Module_ID=2,Student_ID=3,Week=4,SessionAttended=2)
    with pytest.raises(LookupError):
        CRUD_Attendance.read_attendance_by_module(Module_ID=300)#Non-exist
    with pytest.raises(ValueError):
        CRUD_Attendance.read_attendance_by_module(Module_ID=None)#empty
    with pytest.raises(ValueError):
        CRUD_Attendance.read_attendance_by_module(Module_ID=-1)#negative
    with pytest.raises(LookupError):
        CRUD_Attendance.read_attendance_by_student(Student_ID=300)#Non-exist
    with pytest.raises(ValueError):
        CRUD_Attendance.read_attendance_by_student(Student_ID=None)#empty
    with pytest.raises(ValueError):
        CRUD_Attendance.read_attendance_by_student(Student_ID=-1)#negative
    with pytest.raises(LookupError):
        CRUD_Attendance.read_attendance_by_week(Week=200)#Non-exist
    with pytest.raises(ValueError):
        CRUD_Attendance.read_attendance_by_week(Week=None)#empty
    with pytest.raises(ValueError):
        CRUD_Attendance.read_attendance_by_week(Week=-1)#negative

def test_update_attendance(db_session):
    CRUD_Attendance=AttendanceService(db_session)
    new_attend_create=CRUD_Attendance.create_attendance(
        Module_ID=1,
        Student_ID=2,
        Week=3,
        SessionAttended=1
    )
    new_attend_update=CRUD_Attendance.update_attendance(
        Attendance_ID=new_attend_create,
        Module_ID=2,
        Student_ID=3,
        Week=4,
        SessionAttended=2
    )
    re_read_updated=CRUD_Attendance.read_attendance(new_attend_update)
    assert re_read_updated.Module_ID==2
    assert re_read_updated.Student_ID==3
    assert re_read_updated.Week==4
    assert re_read_updated.SessionAttended==2

def test_update_attendance_err(db_session):
    CRUD_Attendance=AttendanceService(db_session)
    new_attend_create=CRUD_Attendance.create_attendance(
        Module_ID=1,
        Student_ID=2,
        Week=3,
        SessionAttended=1
    )
    with pytest.raises(LookupError):
        CRUD_Attendance.update_attendance(
            Attendance_ID=100000,
            Module_ID=2,
            Student_ID=3,
            Week=4,
            SessionAttended=3
        )
    with pytest.raises(ValueError):
        CRUD_Attendance.update_attendance(
            Attendance_ID=new_attend_create,
            Module_ID=None,
            Student_ID=3,
            Week=4,
            SessionAttended=2
        )
    with pytest.raises(ValueError):
        CRUD_Attendance.update_attendance(
            Attendance_ID=new_attend_create,
            Module_ID=3,
            Student_ID=-3,
            Week=4,
            SessionAttended=2
        )
    with pytest.raises(ValueError):
        CRUD_Attendance.update_attendance(
            Attendance_ID=new_attend_create,
            Module_ID=3,
            Student_ID=3,
            Week=500,
            SessionAttended=1
        )
    with pytest.raises(ValueError):
        CRUD_Attendance.update_attendance(
            Attendance_ID=new_attend_create,
            Module_ID=3,
            Student_ID=3,
            Week=5,
            SessionAttended='12'
        )

def test_delete_attendance(db_session):
    CRUD_Attendance=AttendanceService(db_session)
    new_attend_create=CRUD_Attendance.create_attendance(
        Module_ID=1,
        Student_ID=2,
        Week=3,
        SessionAttended=3
    )
    attendance=CRUD_Attendance.read_attendance(Attendance_ID=new_attend_create)
    assert attendance is not None
    delete_attendance=CRUD_Attendance.delete_attendance(Attendance_ID=new_attend_create)
    assert delete_attendance is True
    with pytest.raises(LookupError):
        CRUD_Attendance.read_attendance(Attendance_ID=new_attend_create)

def test_delete_attendance_by_module(db_session):
    CRUD_Attendance=AttendanceService(db_session)
    CRUD_Attendance.create_attendance(
        Module_ID=1,
        Student_ID=2,
        Week=3,
        SessionAttended=4
    )
    CRUD_Attendance.create_attendance(
        Module_ID=1,
        Student_ID=3,
        Week=5,
        SessionAttended=2
    )
    delete_count=CRUD_Attendance.delete_attendance_by_module(Module_ID=1)
    assert delete_count==2

def test_delete_attendance_by_student(db_session):
    CRUD_Attendance=AttendanceService(db_session)
    CRUD_Attendance.create_attendance(
        Module_ID=2,
        Student_ID=2,
        Week=3,
        SessionAttended=4
    )
    CRUD_Attendance.create_attendance(
        Module_ID=1,
        Student_ID=2,
        Week=5,
        SessionAttended=2
    )
    delete_count=CRUD_Attendance.delete_attendance_by_student(Student_ID=2)
    assert delete_count==2

def test_delete_attendance_by_week(db_session):
    CRUD_Attendance=AttendanceService(db_session)
    CRUD_Attendance.create_attendance(
        Module_ID=2,
        Student_ID=2,
        Week=3,
        SessionAttended=2
    )
    CRUD_Attendance.create_attendance(
        Module_ID=1,
        Student_ID=5,
        Week=3,
        SessionAttended=2
    )
    delete_count=CRUD_Attendance.delete_attendance_by_week(Week=3)
    assert delete_count==2

def test_delete_attendance_err(db_session):
    CRUD_Attendance=AttendanceService(db_session)
    CRUD_Attendance.create_attendance(
        Module_ID=2,
        Student_ID=2,
        Week=3,
        SessionAttended=3
    )
    CRUD_Attendance.create_attendance(
        Module_ID=1,
        Student_ID=5,
        Week=3,
        SessionAttended=2
    )
    with pytest.raises(LookupError):
        CRUD_Attendance.delete_attendance(Attendance_ID=100000)# Not exist
    with pytest.raises(LookupError):
        CRUD_Attendance.delete_attendance_by_module(Module_ID=1000000)# Not exist
    with pytest.raises(LookupError):
        CRUD_Attendance.delete_attendance_by_student(Student_ID=1000000)# Not exist
    with pytest.raises(LookupError):
        CRUD_Attendance.delete_attendance_by_week(Week=1000000)# Not exist
        