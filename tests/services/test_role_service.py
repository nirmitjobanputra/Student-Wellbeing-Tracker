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

from app.models.models import Base, Role
from app.services.role_service import RoleService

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
def role_using(db_session):
    role1 = Role(Name='A')
    db_session.add(role1)
    db_session.commit()
    return role1
    
def test_read_role(db_session,role_using):
    CRUD_Role=RoleService(db_session)
    role=CRUD_Role.read_role(role_using.Role_ID)
    assert role.Name=='A'

def test_read_role_by_name(db_session,role_using):
    CRUD_Role=RoleService(db_session)
    role=CRUD_Role.read_role_by_name('A')
    assert role.Role_ID==role_using.Role_ID

def test_list_role(db_session,role_using):
    CRUD_Role=RoleService(db_session)
    role=CRUD_Role.list_role()
    assert len(role)==1

def test_read_err(db_session):
    CRUD_Role=RoleService(db_session)
    with pytest.raises(ValueError):
        CRUD_Role.read_role(None)
    with pytest.raises(ValueError):
        CRUD_Role.read_role(-1)
    with pytest.raises(LookupError):
        CRUD_Role.read_role(10000000)
    with pytest.raises(ValueError):
        CRUD_Role.read_role_by_name(None)
    with pytest.raises(LookupError):
        CRUD_Role.read_role_by_name('whatever')
    