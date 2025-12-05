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

from app.models.models import Base, Course
from app.services.course_service import CourseService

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

#Since Only read, create some information to fill the empty visual table first.
@pytest.fixture
def course_using(db_session):
    course1 = Course(User_ID=2, Name='A')
    db_session.add(course1)
    db_session.commit()
    return course1
    
def test_read_course(db_session,course_using):
    CRUD_Course=CourseService(db_session)
    course=CRUD_Course.read_course(course_using.Course_ID)
    assert course.Name=='A'

def test_read_course_by_name(db_session,course_using):
    CRUD_Course=CourseService(db_session)
    course=CRUD_Course.read_course_by_name('A')
    assert course.Course_ID==course_using.Course_ID

def test_list_course(db_session,course_using):
    CRUD_Course=CourseService(db_session)
    course=CRUD_Course.list_course()
    assert len(course)==1

def test_read_err(db_session):
    CRUD_Course=CourseService(db_session)
    with pytest.raises(ValueError):
        CRUD_Course.read_course(None)
    with pytest.raises(ValueError):
        CRUD_Course.read_course(-1)
    with pytest.raises(LookupError):
        CRUD_Course.read_course(10000000)
    with pytest.raises(ValueError):
        CRUD_Course.read_course_by_name(None)
    with pytest.raises(LookupError):
        CRUD_Course.read_course_by_name('whatever')