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

from app.models.models import Base, Student

from app.services.students_service import StudentService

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

#Test creating student to the memory database
def test_create_student(db_session):
    #Creating
    CRUD_Student=StudentService(db_session)
    new_id_create=CRUD_Student.create_student(
                                       'Test',
                                       'User')
    
    #Test whether the new_id meets the format
    assert isinstance(new_id_create, int)

    #Read the created line, see if the same (Part of the read test,test if it can read the pointed student by student_id)
    #Test will fail either failing on creating or reading
    student=CRUD_Student.read_student(new_id_create)
    assert student.Student_ID == new_id_create
    assert student.First_Name == 'Test'
    assert student.Last_Name  == 'User'
    assert isinstance(student.Student_UID, str)
    assert student.Student_UID != ""

#Edge case test on creating student
def test_create_student_with_err(db_session):
    CRUD_Student=StudentService(db_session)
    with pytest.raises(ValueError):
        CRUD_Student.create_student('', 'User')
    with pytest.raises(ValueError):
        CRUD_Student.create_student('Test', '') #empty is not allowed
    Max_len=30
    with pytest.raises(ValueError):
        CRUD_Student.create_student('A' * (Max_len + 1), 'User')
    with pytest.raises(ValueError):
        CRUD_Student.create_student('Test', 'B' * (Max_len + 1))#Too long name is not allowed

#Testing on listing all students
def test_list_students(db_session):
    CRUD_Student=StudentService(db_session)
    #First make sure the student table is empty
    assert db_session.query(Student).count()==0
    list_id=[]
    list_id.append(CRUD_Student.create_student('List1','List1'))
    list_id.append(CRUD_Student.create_student('List2','List2'))
    student_list=CRUD_Student.get_all_students()
    assert len(list_id)==len(student_list)
    for i in range(len(list_id)):
        assert list_id[i]==student_list[i].Student_ID
    

#Testing updating student information to memory database
def test_update_student(db_session):
    CRUD_Student=StudentService(db_session)
    #Create one student
    new_id_update=CRUD_Student.create_student(
                                              'UpdateFirst',
                                              'UpdateLast')
    
    #Update to the created
    update_student=CRUD_Student.update_student(
                                               new_id_update,
                                               'NewUpdateF',
                                               'NewUpdateL')

    #re-read from the database and see if updated to the database or not
    re_read_updated=CRUD_Student.read_student( new_id_update)
    assert re_read_updated.First_Name == 'NewUpdateF'
    assert re_read_updated.Last_Name == 'NewUpdateL'

#Testing failing update with non-exist student_id
def test_update_illegal_student(db_session):
    CRUD_Student=StudentService(db_session)
    #Using non-exist student_id to test
    #Create one student, make the table un-empty
    new_id_update=CRUD_Student.create_student(
                                              'UpdateFirst',
                                              'UpdateLast')
    with pytest.raises(LookupError):
        CRUD_Student.update_student(
            999999,  # out of student_id range
            '1st',
            '2nd'
        )

    with pytest.raises(ValueError):
            CRUD_Student.update_student(
                -10,  # negative
                '1st',
                '2nd'
            )
    with pytest.raises(ValueError):
            CRUD_Student.update_student(
                'EEE',  # string
                '1st',
                '2nd'
            )
#Add test of deleting by Admin, or other roles
def test_delete_student_admin(db_session):
    CRUD_Student=StudentService(db_session)
    new_student_delete=CRUD_Student.create_student('YF','W')
    student=CRUD_Student.read_student(new_student_delete)
    assert student is not None
    delete_student=CRUD_Student.delete_student('Admin',new_student_delete)
    assert delete_student is True
    with pytest.raises(LookupError):
        CRUD_Student.read_student(new_student_delete)

def test_delete_student_others(db_session):
    CRUD_Student=StudentService(db_session)
    new_student_delete=CRUD_Student.create_student('YF','W')
    student=CRUD_Student.read_student(new_student_delete)
    with pytest.raises(PermissionError):
        CRUD_Student.delete_student('Wellbeing Officer', new_student_delete)
    read_delete_student=CRUD_Student.read_student(new_student_delete)
    assert read_delete_student==student


def test_delete_student_with_err(db_session):
    CRUD_Student=StudentService(db_session)
    with pytest.raises(ValueError):
        CRUD_Student.delete_student('Admin', -1) #negative input to stu_id
    with pytest.raises(ValueError):
        CRUD_Student.delete_student('Admin', 'abc') #string input to stu_id
    with pytest.raises(LookupError):
        CRUD_Student.delete_student('Admin', 99999) #non-exist