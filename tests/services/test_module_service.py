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

from app.models.models import Base, Module
from app.services.module_service import ModuleService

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
def module_using(db_session):
    module1 =Module(Course_ID=2,
                    Name='ABBC',
                    Weeks=8,#8-12
                    SessionsPerWeek=3) #1-3
    db_session.add(module1)
    db_session.commit()
    return module1
    
def test_read_module(db_session,module_using):
    CRUD_Module=ModuleService(db_session)
    module=CRUD_Module.read_module(module_using.Module_ID)
    assert module.Name=='ABBC'


def test_read_module_by_name(db_session,module_using):
    CRUD_Module=ModuleService(db_session)
    module=CRUD_Module.read_module_by_name('ABBC')
    assert module.Module_ID==module_using.Module_ID

def test_read_module_by_course(db_session,module_using):
    CRUD_Module=ModuleService(db_session)
    module=CRUD_Module.read_module_by_course(2)
    assert len(module)==1

def test_read_module_by_week(db_session,module_using):
    CRUD_Module=ModuleService(db_session)
    module=CRUD_Module.read_module_by_week(8)
    assert len(module)==1

def test_read_module_by_sessions(db_session,module_using):
    CRUD_Module=ModuleService(db_session)
    module=CRUD_Module.read_module_by_sessions(3)
    assert len(module)==1

def test_list_module(db_session,module_using):
    CRUD_Module=ModuleService(db_session)
    module=CRUD_Module.list_module()
    assert len(module)==1

def test_read_err(db_session):
    CRUD_Module=ModuleService(db_session)
    with pytest.raises(ValueError):
        CRUD_Module.read_module(None)
    with pytest.raises(ValueError):
        CRUD_Module.read_module(-1)
    with pytest.raises(LookupError):
        CRUD_Module.read_module(10000000)
    with pytest.raises(ValueError):
        CRUD_Module.read_module_by_name(None)
    with pytest.raises(LookupError):
        CRUD_Module.read_module_by_name('whatever')
    with pytest.raises(ValueError):
        CRUD_Module.read_module_by_course(None)
    with pytest.raises(ValueError):
        CRUD_Module.read_module_by_course(-1)
    with pytest.raises(LookupError):
        CRUD_Module.read_module_by_course(100000)
    with pytest.raises(ValueError):
        CRUD_Module.read_module_by_week(None)
    with pytest.raises(ValueError):
        CRUD_Module.read_module_by_week(-1)
    with pytest.raises(LookupError):
        CRUD_Module.read_module_by_week(15)
    with pytest.raises(ValueError):
        CRUD_Module.read_module_by_sessions(None)
    with pytest.raises(ValueError):
        CRUD_Module.read_module_by_sessions(-1)
    with pytest.raises(LookupError):
        CRUD_Module.read_module_by_sessions(15)
        
