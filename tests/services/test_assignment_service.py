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

from app.models.models import Base, Assignment
from app.services.assignment_service import AssignmentService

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
    
#create test, allowed for Admin, all course director, rejected for Wellbeing Officer
def test_create_assignment_admin(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    new_id_create=CRUD_Assignment.create_assignment(
        Role='Admin',
        Module_ID=1,
        Name='Maths',
        Deadline=datetime(2025, 1, 15, 14, 30, 0)
    )
    assert isinstance(new_id_create, int)
    assignment=CRUD_Assignment.read_assignment('Admin',new_id_create)
    assert assignment.Module_ID==1
    assert assignment.Name=='Maths'
    assert assignment.Deadline==datetime(2025, 1, 15, 14, 30, 0)
    assert assignment.Assignment_UID != ''
    assert isinstance(assignment.Assignment_UID , str)
    
def test_create_assignment_WO(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    with pytest.raises(PermissionError):
        CRUD_Assignment.create_assignment(
            Role='Wellbeing Officer',
            Module_ID=1,
            Name='Maths',
            Deadline=datetime.now()
        )
        
def test_create_assignment_CD(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    new_id_create=CRUD_Assignment.create_assignment(
        Role='AI Course Director',
        Module_ID=2,
        Name='AI',
        Deadline=datetime(2025, 1, 16, 14, 30, 1)
    )
    assert isinstance(new_id_create, int)
    assignment=CRUD_Assignment.read_assignment('Admin',new_id_create)
    assert assignment.Module_ID==2
    assert assignment.Name=='AI'
    assert assignment.Deadline==datetime(2025, 1, 16, 14, 30, 1)
    assert assignment.Assignment_UID != ''
    assert isinstance(assignment.Assignment_UID , str)
    
def test_create_assignment_with_err(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    with pytest.raises(ValueError):
        CRUD_Assignment.create_assignment(
            Role='Admin',
            Module_ID='2', #Wrong format of Module_ID
            Name='Maths',
            Deadline=datetime.now()
        )
    with pytest.raises(ValueError):
        CRUD_Assignment.create_assignment(
            Role='Admin',
            Module_ID=2, 
            Name=' ', #Empty input
            Deadline=datetime.now()
        )
    with pytest.raises(ValueError):
        CRUD_Assignment.create_assignment(
            Role='Admin',
            Module_ID=2, 
            Name='Maths', 
            Deadline='now' #Invalid input
           )
    with pytest.raises(ValueError):
        CRUD_Assignment.create_assignment(
            Role='Admin',
            Module_ID=2, 
            Name='Maths', 
            Deadline=None 
           )

    with pytest.raises(ValueError):
        CRUD_Assignment.create_assignment(
            Role='Admin',
            Module_ID=-20, 
            Name='Maths', 
            Deadline=datetime.now() 
           )
    with pytest.raises(ValueError):
        CRUD_Assignment.create_assignment(
            Role='Admin',
            Module_ID=2, 
            Name=1, 
            Deadline=datetime.now()
           )
    with pytest.raises(ValueError):
        CRUD_Assignment.create_assignment(
            Role='Admin',
            Module_ID=2, 
            Name=None, 
            Deadline=datetime.now() 
           )
        
#Read test,allowed for Admin, all course director, rejected for Wellbeing Officer
def test_list_assignment_by_admin(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    assert db_session.query(Assignment).count()==0
    CRUD_Assignment.create_assignment(Role='Admin',Module_ID=2,Name='AI',Deadline=datetime(2025, 1, 16, 14, 30, 1))
    CRUD_Assignment.create_assignment(Role='Admin',Module_ID=3,Name='Math',Deadline=datetime(2025, 1, 17, 18, 30, 1))
    assignment_list=CRUD_Assignment.list_assignment(Role='Admin')
    assert len(assignment_list)==2
    
def test_list_assignment_by_CD(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    assert db_session.query(Assignment).count()==0
    CRUD_Assignment.create_assignment(Role='Admin',Module_ID=2,Name='AI',Deadline=datetime(2025, 1, 16, 14, 30, 1))
    CRUD_Assignment.create_assignment(Role='Admin',Module_ID=3,Name='Math',Deadline=datetime(2025, 1, 17, 18, 30, 1))
    assignment_list=CRUD_Assignment.list_assignment(Role='Engineering Course Director')
    assert len(assignment_list)==2
    
def test_list_assignment_by_WO(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    assert db_session.query(Assignment).count()==0
    CRUD_Assignment.create_assignment(Role='Admin',Module_ID=2,Name='AI',Deadline=datetime(2025, 1, 16, 14, 30, 1))
    CRUD_Assignment.create_assignment(Role='Admin',Module_ID=3,Name='Math',Deadline=datetime(2025, 1, 17, 18, 30, 1))
    with pytest.raises(PermissionError):
        CRUD_Assignment.list_assignment(Role='Wellbeing Officer')

def test_read_assignment_by_module_admin(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    assert db_session.query(Assignment).count()==0
    CRUD_Assignment.create_assignment( Role='Admin',Module_ID=2,Name='AI',Deadline=datetime(2025, 1, 16, 14, 30, 1))
    CRUD_Assignment.create_assignment( Role='Admin',Module_ID=2,Name='Math',Deadline=datetime(2025, 1, 17, 18, 30, 1))
    assignment_module=CRUD_Assignment.read_assignment_by_module(Role='Admin',Module_ID=2)
    assert len(assignment_module)==2
    assert all(assign.Module_ID==2 for assign in assignment_module)
    
def test_read_assignment_by_module_CD(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    assert db_session.query(Assignment).count()==0
    CRUD_Assignment.create_assignment( Role='Admin',Module_ID=2,Name='AI',Deadline=datetime(2025, 1, 16, 14, 30, 1))
    CRUD_Assignment.create_assignment( Role='Admin',Module_ID=2,Name='Math',Deadline=datetime(2025, 1, 17, 18, 30, 1))
    assignment_module=CRUD_Assignment.read_assignment_by_module(Role='AI Course Director',Module_ID=2)
    assert len(assignment_module)==2
    assert all(assign.Module_ID==2 for assign in assignment_module)
    
def test_read_assignment_by_module_WO(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    assert db_session.query(Assignment).count()==0
    CRUD_Assignment.create_assignment( Role='Admin',Module_ID=2,Name='AI',Deadline=datetime(2025, 1, 16, 14, 30, 1))
    CRUD_Assignment.create_assignment( Role='Admin',Module_ID=2,Name='Math',Deadline=datetime(2025, 1, 17, 18, 30, 1))
    with pytest.raises(PermissionError):
        CRUD_Assignment.read_assignment_by_module(Role='Wellbeing Officer',Module_ID=2)
        
def test_read_assignment_on_deadline_admin(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    assert db_session.query(Assignment).count()==0
    CRUD_Assignment.create_assignment( Role='Admin',Module_ID=1,Name='AI',Deadline=datetime(2025, 1, 17, 18, 30, 1))
    CRUD_Assignment.create_assignment( Role='Admin',Module_ID=2,Name='Math',Deadline=datetime(2025, 1, 17, 18, 30, 1))
    deadline_assignment=CRUD_Assignment.read_assignment_on_deadline(Role='Admin',Deadline=datetime(2025, 1, 17, 18, 30, 1))
    assert len(deadline_assignment)==2
    assert all(assign.Deadline==datetime(2025, 1, 17, 18, 30, 1) for assign in deadline_assignment)
    
def test_read_assignment_before_deadline_admin(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    assert db_session.query(Assignment).count()==0
    CRUD_Assignment.create_assignment( Role='Admin',Module_ID=1,Name='AI',Deadline=datetime(2025, 1, 17, 18, 30, 1))
    CRUD_Assignment.create_assignment( Role='Admin',Module_ID=2,Name='Math',Deadline=datetime(2025, 1, 17, 18, 30, 1))
    deadline_assignment=CRUD_Assignment.read_assignment_before_deadline(Role='Admin',Deadline=datetime(2025, 2, 17, 18, 30, 1))
    assert len(deadline_assignment)==2
    assert all(assign.Deadline<datetime(2025, 2, 17, 18, 30, 1) for assign in deadline_assignment)
    
def test_read_assignment_after_deadline_admin(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    assert db_session.query(Assignment).count()==0
    CRUD_Assignment.create_assignment( Role='Admin',Module_ID=1,Name='AI',Deadline=datetime(2025, 1, 17, 18, 30, 1))
    CRUD_Assignment.create_assignment( Role='Admin',Module_ID=2,Name='Math',Deadline=datetime(2025, 1, 17, 18, 30, 1))
    deadline_assignment=CRUD_Assignment.read_assignment_after_deadline(Role='Admin',Deadline=datetime(2025, 1, 15, 18, 30, 1))
    assert len(deadline_assignment)==2
    assert all(assign.Deadline>datetime(2025, 1, 15, 18, 30, 1) for assign in deadline_assignment)

def test_read_assignment_with_err(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    assert db_session.query(Assignment).count()==0
    err=CRUD_Assignment.create_assignment( Role='Admin',Module_ID=2,Name='AI',Deadline=datetime(2025, 1, 16, 14, 30, 1))
    with pytest.raises(PermissionError):
        CRUD_Assignment.read_assignment('Wellbeing Officer',err)
    with pytest.raises(ValueError):
        CRUD_Assignment.read_assignment('Admin',-1)
    with pytest.raises(ValueError):
        CRUD_Assignment.read_assignment_by_module('Admin',-1)
    with pytest.raises(PermissionError):
        CRUD_Assignment.read_assignment_on_deadline('Wellbeing Officer',datetime(2025, 1, 16, 14, 30, 1))
    with pytest.raises(ValueError):
        CRUD_Assignment.read_assignment_on_deadline('Admin',-1)
    with pytest.raises(PermissionError):
        CRUD_Assignment.read_assignment_before_deadline('Wellbeing Officer',datetime(2025, 1, 16, 14, 30, 1))
    with pytest.raises(ValueError):
        CRUD_Assignment.read_assignment_before_deadline('Admin',-1)
    with pytest.raises(PermissionError):
        CRUD_Assignment.read_assignment_after_deadline('Wellbeing Officer',datetime(2025, 1, 16, 14, 30, 1))
    with pytest.raises(ValueError):
        CRUD_Assignment.read_assignment_after_deadline('Admin',-1)
        
# Then update
def test_update_assignment_admin(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    new_assign_update=CRUD_Assignment.create_assignment(
                                           Role='Admin',
                                           Module_ID=1,
                                           Name='AI',
                                           Deadline=datetime(2025, 1, 17, 18, 30, 1))
    update_assign=CRUD_Assignment.update_assignment(
                                           Assignment_ID=new_assign_update,
                                           Role='Admin',
                                           Module_ID=3,
                                           Name='Math',
                                           Deadline=datetime(2025, 3, 17, 18, 30, 1))
    re_read_updated=CRUD_Assignment.read_assignment('Admin',new_assign_update)
    assert re_read_updated.Module_ID==3
    assert re_read_updated.Name=='Math'
    assert re_read_updated.Deadline==datetime(2025, 3, 17, 18, 30, 1)
    
def test_update_assignment_WO(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    new_assign_update=CRUD_Assignment.create_assignment(
                                           Role='Admin',
                                           Module_ID=1,
                                           Name='AI',
                                           Deadline=datetime(2025, 1, 17, 18, 30, 1))
    with pytest.raises(PermissionError):
        CRUD_Assignment.update_assignment(
                                           Assignment_ID=new_assign_update,
                                           Role='Wellbeing Officer',
                                           Module_ID=3,
                                           Name='Math',
                                           Deadline=datetime(2025, 3, 17, 18, 30, 1))

def test_update_assignment_err(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    new_assign_update=CRUD_Assignment.create_assignment(
                                           Role='Admin',
                                           Module_ID=1,
                                           Name='AI',
                                           Deadline=datetime(2025, 1, 17, 18, 30, 1))
    with pytest.raises(ValueError): #Module_ID
        CRUD_Assignment.update_assignment(
                                           Assignment_ID=new_assign_update,
                                           Role='Admin',
                                           Module_ID='3',
                                           Name='Math',
                                           Deadline=datetime(2025, 3, 17, 18, 30, 1))
    with pytest.raises(ValueError): #Name
        CRUD_Assignment.update_assignment(
                                           Assignment_ID=new_assign_update,
                                           Role='Admin',
                                           Module_ID=1,
                                           Name='  ',
                                           Deadline=datetime(2025, 1, 17, 18, 30, 1))
    with pytest.raises(ValueError): #Assignment_ID(None)
        CRUD_Assignment.update_assignment(
                                           Assignment_ID=None,
                                           Role='Admin',
                                           Module_ID=1,
                                           Name='Math',
                                           Deadline=datetime(2025, 1, 17, 18, 30, 1))
    with pytest.raises(ValueError): #Deadline
        CRUD_Assignment.update_assignment(
                                           Assignment_ID=new_assign_update,
                                           Role='Admin',
                                           Module_ID=3,
                                           Name='Math',
                                           Deadline=1)
    with pytest.raises(LookupError): #Assignment_ID(not exist)
        CRUD_Assignment.update_assignment(
                                           Assignment_ID=10000,
                                           Role='Admin',
                                           Module_ID=3,
                                           Name='Math',
                                           Deadline=datetime(2025, 3, 17, 18, 30, 1))


#Then delete
def test_delete_assignment_admin(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    new_assign_delete=CRUD_Assignment.create_assignment(
                                           Role='Admin',
                                           Module_ID=1,
                                           Name='AI',
                                           Deadline=datetime(2025, 1, 17, 18, 30, 1))
    assignment=CRUD_Assignment.read_assignment(Role='Admin',Assignment_ID=new_assign_delete)
    assert assignment is not None
    delete_assignment=CRUD_Assignment.delete_assignment(Role='Admin',Assignment_ID=new_assign_delete)
    assert delete_assignment is True
    assignment=CRUD_Assignment.read_assignment(Role='Admin',Assignment_ID=new_assign_delete)
    assert assignment is None
        
def test_delete_assignment_WO(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    new_assign_delete=CRUD_Assignment.create_assignment(
                                           Role='Admin',
                                           Module_ID=1,
                                           Name='AI',
                                           Deadline=datetime(2025, 1, 17, 18, 30, 1))
    assignment=CRUD_Assignment.read_assignment(Role='Admin',Assignment_ID=new_assign_delete)
    assert assignment is not None
    with pytest.raises(PermissionError):
        CRUD_Assignment.delete_assignment(Role='Wellbeing Officer',Assignment_ID=new_assign_delete)
    read_delete_assignment=CRUD_Assignment.read_assignment(Role='Admin',Assignment_ID=new_assign_delete)
    assert read_delete_assignment==assignment
    
def test_delete_non_exist_assignment(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    with pytest.raises(LookupError):
        CRUD_Assignment.delete_assignment(Role='Admin',Assignment_ID=999999999)
        
def test_delete_assignment_by_module_admin(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    CRUD_Assignment.create_assignment(
                                       Role='Admin',
                                       Module_ID=1,
                                       Name='AI',
                                       Deadline=datetime(2025, 1, 17, 18, 30, 1))
    CRUD_Assignment.create_assignment(
                                   Role='Admin',
                                   Module_ID=1,
                                   Name='Math',
                                   Deadline=datetime(2025, 1, 18, 18, 30, 1))
    delete_count=CRUD_Assignment.delete_assignment_by_module(Role='Admin', Module_ID=1)
    assert delete_count==2
    
def test_delete_assignment_by_module_WO(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    CRUD_Assignment.create_assignment(
                                       Role='Admin',
                                       Module_ID=1,
                                       Name='AI',
                                       Deadline=datetime(2025, 1, 17, 18, 30, 1))
    CRUD_Assignment.create_assignment(
                                   Role='Admin',
                                   Module_ID=1,
                                   Name='Math',
                                   Deadline=datetime(2025, 1, 18, 18, 30, 1))
    with pytest.raises(PermissionError):
        CRUD_Assignment.delete_assignment_by_module(Role='Wellbeing Officer', Module_ID=1)
        
def test_delete_err(db_session):
    CRUD_Assignment=AssignmentService(db_session)
    CRUD_Assignment.create_assignment(
                                       Role='Admin',
                                       Module_ID=1,
                                       Name='AI',
                                       Deadline=datetime(2025, 1, 17, 18, 30, 1))
    CRUD_Assignment.create_assignment(
                                   Role='Admin',
                                   Module_ID=1,
                                   Name='Math',
                                   Deadline=datetime(2025, 1, 18, 18, 30, 1))

    with pytest.raises(LookupError):
        CRUD_Assignment.delete_assignment_by_module(Role='Admin', Module_ID=22)
    with pytest.raises(ValueError):
        CRUD_Assignment.delete_assignment(Role='Admin', Assignment_ID=None)
    with pytest.raises(ValueError):
        CRUD_Assignment.delete_assignment_by_module(Role='Admin', Module_ID=-22)