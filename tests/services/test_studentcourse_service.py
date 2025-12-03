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

from app.models.models import Base, StudentCourse

from app.services.studentcourse_service import StudentCourseService
# Creating memory database
@pytest.fixture
def db_session():
    # Use in-memory SQLite database for testing - this is used for SQLAlchemy to specify to use 
    # SQLite driver and create database in RAM rather than writing it onto the disk.
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()

def test_create_studentcourse(db_session):
    CRUD_StudentCourse=StudentCourseService(db_session)
    new_id_create=CRUD_StudentCourse.create_studentcourse(
                                       Course_ID=1,
                                       Student_ID=2)
    
    #Test whether the new_id meets the format
    assert isinstance(new_id_create, int)
    studentcourse=CRUD_StudentCourse.read_studentcourse(new_id_create)
    assert studentcourse.StudentCourse_ID == new_id_create
    assert studentcourse.Course_ID == 1
    assert studentcourse.Student_ID  == 2
    assert isinstance(studentcourse.StudentCourse_UID, str)
    assert studentcourse.StudentCourse_UID != ""

def test_create_studentcourse_with_err(db_session):
    CRUD_StudentCourse=StudentCourseService(db_session)
    with pytest.raises(ValueError):
        CRUD_StudentCourse.create_studentcourse(None, 1)
    with pytest.raises(ValueError):
        CRUD_StudentCourse.create_studentcourse(1, 'YF')

def test_read_studentcourse_by_student(db_session):
    CRUD_StudentCourse=StudentCourseService(db_session)
    assert db_session.query(StudentCourse).count()==0
    CRUD_StudentCourse.create_studentcourse(Course_ID=2,Student_ID=4)
    CRUD_StudentCourse.create_studentcourse(Course_ID=3,Student_ID=4)
    studentcourse=CRUD_StudentCourse.read_studentcourse_by_student(Student_ID=4)
    assert len(studentcourse)==2
    assert all(sc.Student_ID==4 for sc in studentcourse)

def test_read_studentcourse_by_course(db_session):
    CRUD_StudentCourse=StudentCourseService(db_session)
    assert db_session.query(StudentCourse).count()==0
    CRUD_StudentCourse.create_studentcourse(Course_ID=3,Student_ID=2)
    CRUD_StudentCourse.create_studentcourse(Course_ID=3,Student_ID=1)
    studentcourse=CRUD_StudentCourse.read_studentcourse_by_course(Course_ID=3)
    assert len(studentcourse)==2
    assert all(sc.Course_ID==3 for sc in studentcourse)
    
def test_list_studentcourse(db_session):
    CRUD_StudentCourse=StudentCourseService(db_session)
    CRUD_StudentCourse.create_studentcourse(Course_ID=2,Student_ID=3)
    CRUD_StudentCourse.create_studentcourse(Course_ID=3,Student_ID=4)
    studentcourse_list=CRUD_StudentCourse.list_studentcourse()
    assert len(studentcourse_list)==2

def test_read_studentcourse_with_err(db_session):
    CRUD_StudentCourse=StudentCourseService(db_session)
    assert db_session.query(StudentCourse).count()==0
    CRUD_StudentCourse.create_studentcourse(Course_ID=2,Student_ID=4)
    CRUD_StudentCourse.create_studentcourse(Course_ID=3,Student_ID=4)
    with pytest.raises(LookupError):
        CRUD_StudentCourse.read_studentcourse_by_course(Course_ID=100)#non-exist
    with pytest.raises(ValueError):
        CRUD_StudentCourse.read_studentcourse_by_course(Course_ID=None)#empty
    with pytest.raises(ValueError):
        CRUD_StudentCourse.read_studentcourse_by_course(Course_ID=-1)#negative
    with pytest.raises(LookupError):
        CRUD_StudentCourse.read_studentcourse_by_student(Student_ID=100)#non-exist
    with pytest.raises(ValueError):
        CRUD_StudentCourse.read_studentcourse_by_student(Student_ID=None)#empty
    with pytest.raises(ValueError):
        CRUD_StudentCourse.read_studentcourse_by_student(Student_ID=-1)#negative
    with pytest.raises(LookupError):
        CRUD_StudentCourse.read_studentcourse(StudentCourse_ID=100)#non-exist
    with pytest.raises(ValueError):
        CRUD_StudentCourse.read_studentcourse(StudentCourse_ID=None)#empty
    with pytest.raises(ValueError):
        CRUD_StudentCourse.read_studentcourse(StudentCourse_ID=-1)#negative

def test_update_studentcourse(db_session):
    CRUD_StudentCourse=StudentCourseService(db_session)
    new_id=CRUD_StudentCourse.create_studentcourse(Course_ID=2,Student_ID=4)
    new_update=CRUD_StudentCourse.update_studentcourse(StudentCourse_ID=new_id,Course_ID=3,Student_ID=3)
    re_read_updated=CRUD_StudentCourse.read_studentcourse(new_update)
    assert re_read_updated.Course_ID==3
    assert re_read_updated.Student_ID==3

def test_update_studentcourse_err(db_session):
    CRUD_StudentCourse=StudentCourseService(db_session)
    new_id=CRUD_StudentCourse.create_studentcourse(Course_ID=2,Student_ID=4)
    with pytest.raises(LookupError):
        CRUD_StudentCourse.update_studentcourse(StudentCourse_ID=1000000,Course_ID=3,Student_ID=3) #non-exist
    with pytest.raises(ValueError):
        CRUD_StudentCourse.update_studentcourse(StudentCourse_ID=None,Course_ID=3,Student_ID=3) # empty(also different type)
    with pytest.raises(ValueError):
        CRUD_StudentCourse.update_studentcourse(StudentCourse_ID=-1,Course_ID=3,Student_ID=3)#negative
    with pytest.raises(ValueError):
        CRUD_StudentCourse.update_studentcourse(StudentCourse_ID=new_id,Course_ID=None,Student_ID=3) # empty
    with pytest.raises(ValueError):
        CRUD_StudentCourse.update_studentcourse(StudentCourse_ID=new_id,Course_ID=-3,Student_ID=3)#negative
    with pytest.raises(ValueError):
        CRUD_StudentCourse.update_studentcourse(StudentCourse_ID=new_id,Course_ID=1,Student_ID=None) # empty
    with pytest.raises(ValueError):
        CRUD_StudentCourse.update_studentcourse(StudentCourse_ID=new_id,Course_ID=5,Student_ID=-3)#negative

def test_delete_studentcourse(db_session):
    CRUD_StudentCourse=StudentCourseService(db_session)
    new_id=CRUD_StudentCourse.create_studentcourse(Course_ID=2,Student_ID=4)
    studentcourse=CRUD_StudentCourse.read_studentcourse(StudentCourse_ID=new_id)
    assert studentcourse is not None
    delete_studentcourse=CRUD_StudentCourse.delete_studentcourse(StudentCourse_ID=new_id)
    assert delete_studentcourse is True
    with pytest.raises(LookupError):
        CRUD_StudentCourse.read_studentcourse(StudentCourse_ID=new_id)

def test_delete_err(db_session):
    CRUD_StudentCourse=StudentCourseService(db_session)
    new_id=CRUD_StudentCourse.create_studentcourse(Course_ID=2,Student_ID=4)
    with pytest.raises(LookupError):
        CRUD_StudentCourse.delete_studentcourse(StudentCourse_ID=100000)# Not exist
    with pytest.raises(ValueError):
        CRUD_StudentCourse.delete_studentcourse(StudentCourse_ID=None)# empty
    with pytest.raises(ValueError):
        CRUD_StudentCourse.delete_studentcourse(StudentCourse_ID=-1)# negative
        