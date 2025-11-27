import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys
import os
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if root_dir not in sys.path:
    sys.path.append(root_dir)
app_dir = os.path.join(root_dir, 'app')
if app_dir not in sys.path:
    sys.path.append(app_dir)

from models.models import Base, Student

from app.repositories import students_repo as CRUD_Student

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
#====================================================================================================================================
#Test creating student to the memory database
def test_create_student(db_session):
    #Creating
    new_id_create=CRUD_Student.create_student(db_session,
                                       'Test',
                                       'User')
    
    #Test whether the new_id meets the format
    assert isinstance(new_id_create, int)

    #Read the created line, see if the same (Part of the read test,test if it can read the pointed student by student_id)
    #Test will fail either failing on creating or reading
    student=CRUD_Student.read_student(db_session, new_id_create)
    assert student.Student_ID == new_id_create
    assert student.First_Name == 'Test'
    assert student.Last_Name  == 'User'
    assert isinstance(student.Student_UID, str)
    assert student.Student_UID != ""
#====================================================================================================================================
#Edge case test on creating student
def test_create_student_with_err(db_session):
    assert CRUD_Student.create_student(db_session,'','User') is None
    assert CRUD_Student.create_student(db_session,'Test','') is None #empty is not allowed
    Max_len=30
    assert CRUD_Student.create_student(db_session,'A'*(Max_len+1), 'User') is None
    assert CRUD_Student.create_student(db_session,'Test', 'B'*(Max_len+1)) is None#Too long name is not allowed
#====================================================================================================================================
#Testing on listing all students
def test_list_students(db_session):
    #First make sure the student table is empty
    assert db_session.query(Student).count()==0
    list_id=[]
    list_id.append(CRUD_Student.create_student(db_session,'List1','List1'))
    list_id.append(CRUD_Student.create_student(db_session,'List2','List2'))
    student_list=CRUD_Student.list_student(db_session)
    assert len(list_id)==2
    
#====================================================================================================================================
#Testing updating student information to memory database
def test_update_student(db_session):
    #Create one student
    new_id_update=CRUD_Student.create_student(db_session,
                                              'UpdateFirst',
                                              'UpdateLast')
    
    #Update to the created
    update_student=CRUD_Student.update_student(db_session,
                                               new_id_update,
                                               'NewUpdateF',
                                               'NewUpdateL')

    #re-read from the database and see if updated to the database or not
    re_read_updated=CRUD_Student.read_student(db_session, new_id_update)
    assert re_read_updated.First_Name == 'NewUpdateF'
    assert re_read_updated.Last_Name == 'NewUpdateL'
#====================================================================================================================================
#Testing failing update with non-exist student_id
def test_update_nonexist_student(db_session):
    #Using non-exist student_id to test
    #Create one student, make the table un-empty
    new_id_update=CRUD_Student.create_student(db_session,
                                              'UpdateFirst',
                                              'UpdateLast')
    update_non_exist=CRUD_Student.update_student(db_session,
                                               999999,
                                               '1st',
                                               '2nd')
    assert update_non_exist is None
#====================================================================================================================================
#Test deleting the pointed student
def test_delete_student(db_session):
    new_id_delete=CRUD_Student.create_student(db_session,
                                              'DeleteFirst',
                                              'DeleteLast')
    #Test whether created successfully
    student=CRUD_Student.read_student(db_session, new_id_delete)
    assert student is not None

    delete_student=CRUD_Student.delete_student(db_session,new_id_delete)
    assert delete_student is True
    #Read the deleted from database and see whether exists or not
    read_delete_student=CRUD_Student.read_student(db_session, new_id_delete)
    assert read_delete_student is None
    
#====================================================================================================================================
#Test failing on deleting nonexist student
def test_delete_nonexist_student(db_session):
    delete_nonexist_student=CRUD_Student.delete_student(db_session,99999)
    assert delete_nonexist_student is False

    

    

    

    

    
    
    
    
