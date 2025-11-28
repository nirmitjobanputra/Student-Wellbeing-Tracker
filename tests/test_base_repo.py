import sys
import os
import pytest
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError, InvalidRequestError
from sqlalchemy.orm.exc import UnmappedInstanceError
from datetime import datetime, timedelta
import uuid

# Add parent directory to path
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(root_dir)
# app directory is already implicitly in path if root_dir is added, but lets be safe
sys.path.append(os.path.join(root_dir, 'app'))

from app.repositories.assignment_repo import AssignmentRepo
from app.models.models import Base, Assignment, Course, User, Role, Module


@pytest.fixture
def db_session():
    engine = create_engine('sqlite:///:memory:')

    # Enable foreign key constraints for SQLite
    @event.listens_for(engine, 'connect')
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute('PRAGMA foreign_keys=ON')
        cursor.close()

    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


@pytest.fixture
def assignment_repo(db_session):
    return AssignmentRepo(db_session)


@pytest.fixture
def sample_course(db_session):
    # Create dependencies first
    role = Role(Role_ID=1, Name='TestRole')
    db_session.add(role)

    user = User(
        User_ID=1,
        Role_ID=1,
        Email='test@test.com',
        First_Name='Test',
        Last_Name='User',
        Password='hash'
    )
    db_session.add(user)
    db_session.commit()

    course = Course(
        Course_ID=1,
        User_ID=1,
        Name='Test Course'
    )
    db_session.add(course)
    db_session.commit()
    return course


@pytest.fixture
def sample_module(db_session, sample_course):
    module = Module(
        Module_ID=1,
        Course_ID=sample_course.Course_ID,
        Name='Test Module',
        Weeks=10,
        SessionsPerWeek=2
    )
    db_session.add(module)
    db_session.commit()
    return module


@pytest.fixture
def sample_assignment(sample_module):
    return Assignment(
        Assignment_ID=1,
        Module_ID=sample_module.Module_ID,
        Name='Test Assignment',
        Deadline=datetime.now() + timedelta(days=7),
        Assignment_UID=str(uuid.uuid4())
    )


def test_base_shouldSuccessfullyAdd(assignment_repo, sample_assignment):
    assignment_repo.add(sample_assignment)

    retrieved = assignment_repo.get_by_id(1)
    assert retrieved is not None
    assert retrieved.Name == 'Test Assignment'


def test_base_shouldSuccessfullyGetAll(assignment_repo, sample_assignment):
    assignment_repo.add(sample_assignment)

    all_assignments = assignment_repo.get_all()
    assert len(all_assignments) == 1
    assert all_assignments[0].Name == 'Test Assignment'


def test_base_shouldSuccessfullyGetById(assignment_repo, sample_assignment):
    assignment_repo.add(sample_assignment)

    retrieved = assignment_repo.get_by_id(1)
    assert retrieved is not None
    assert retrieved.Assignment_ID == 1


def test_base_shouldSuccessfullyUpdate(assignment_repo, sample_assignment):
    assignment_repo.add(sample_assignment)

    sample_assignment.Name = 'Updated Assignment'
    assignment_repo.update(sample_assignment)

    updated = assignment_repo.get_by_id(1)
    assert updated.Name == 'Updated Assignment'


def test_base_shouldSuccessfullyDelete(assignment_repo, sample_assignment):
    assignment_repo.add(sample_assignment)

    assignment_repo.delete(sample_assignment)

    assert assignment_repo.get_by_id(1) is None
    assert len(assignment_repo.get_all()) == 0


def test_base_duplicateShouldNotAdd(assignment_repo, sample_assignment):
    assignment_repo.add(sample_assignment)

    # Create a duplicate assignment with the same ID
    duplicate_assignment = Assignment(
        Assignment_ID=1,
        Module_ID=sample_assignment.Module_ID,
        Name='Duplicate Assignment',
        Deadline=datetime.now() + timedelta(days=7)
    )

    with pytest.raises(IntegrityError):
        assignment_repo.add(duplicate_assignment)


def test_base_IdDoesntExistShouldReturnNone(assignment_repo):
    retrieved = assignment_repo.get_by_id(999)
    assert retrieved is None


def test_base_deleteShouldFailIfIdDoesntExist(assignment_repo):
    # Create an object that is NOT added to the session
    non_existent_assignment = Assignment(
        Assignment_ID=999,
        Module_ID=1,
        Name='Non Existent',
        Deadline=datetime.now()
    )

    # SQLAlchemys delete expects an attached object or a query.
    # If we pass a detached/transient object to session.delete(), it might raise UnmappedInstanceError
    # if its not persisted.

    with pytest.raises(InvalidRequestError):
        assignment_repo.delete(non_existent_assignment)


def test_base_addShouldFailIfForeignKeyInvalid(assignment_repo):
    # Assignment with non-existent Module_ID
    invalid_assignment = Assignment(
        Assignment_ID=2,
        Module_ID=999,  # Assuming 999 doesn't exist
        Name='Invalid FK Assignment',
        Deadline=datetime.now()
    )

    with pytest.raises(IntegrityError):
        assignment_repo.add(invalid_assignment)
