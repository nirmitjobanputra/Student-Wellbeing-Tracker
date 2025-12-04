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

from app.models.models import Base, User
from app.services.user_service import UserService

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
def user_using(db_session):
    user1 = User(
        Role_ID=1,
        Email='alice@example.com',
        First_Name='A',
        Last_Name='B',
        Password = '123456'
        
    )
    db_session.add(user1)
    db_session.commit()
    return user1
def test_read_user(db_session,user_using):
    CRUD_User=UserService(db_session)
    user=CRUD_User.read_user(user_using.User_ID)
    assert user.Role_ID==1
    assert user.Email=='alice@example.com'
    assert user.First_Name=='A'
    assert user.Last_Name=='B'
    assert user.Password == '123456'

def test_read_user_by_email(db_session,user_using):
    CRUD_User=UserService(db_session)
    user=CRUD_User.read_user_by_email('alice@example.com')
    assert user.Role_ID==1
    assert user.First_Name=='A'
    assert user.Last_Name=='B'
    assert user.Password == '123456'

def test_list_user(db_session,user_using):
    CRUD_User=UserService(db_session)
    user=CRUD_User.list_user()
    assert len(user)==1

def test_read_err(db_session):
    CRUD_User=UserService(db_session)
    with pytest.raises(ValueError):
        CRUD_User.read_user(None)
    with pytest.raises(ValueError):
        CRUD_User.read_user(-1)
    with pytest.raises(LookupError):
        CRUD_User.read_user(10000000)
    with pytest.raises(ValueError):
        CRUD_User.read_user_by_email(None)
    with pytest.raises(LookupError):
        CRUD_User.read_user_by_email('abc@warwick.com')
    