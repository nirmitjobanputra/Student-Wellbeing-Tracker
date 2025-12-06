import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker
import sys
import os
import bcrypt

# Add parent directory to path to import seed_db
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(root_dir)
# Add app directory to path to import models (avoiding app.py conflict)
sys.path.append(os.path.join(root_dir, 'app'))

from app.models.models import Base, Role, User, Course, Student, Module, StudentCourse, Survey, Assignment, AssignmentSubmission, Attendance
from seed_db import seed_data, TEST_CREDENTIALS

@pytest.fixture
def db_session():
    # Use in-memory SQLite database for testing
    engine = create_engine('sqlite:///:memory:')
    
    # Enable foreign key constraints for SQLite
    from sqlalchemy import event
    def _fk_pragma_on_connect(dbapi_con, con_record):
        dbapi_con.execute('pragma foreign_keys=ON')
        
    event.listen(engine, 'connect', _fk_pragma_on_connect)

    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


# ============================================================================
# Role Seeding Tests

def test_role_seeding(db_session):
    """Test that Role table is correctly seeded by seed_data."""
    # Run seed_data using the engine bound to the session
    seed_data(db_session.bind)

    # Verify roles are present
    stored_roles = db_session.query(Role).all()
    assert len(stored_roles) > 0, "Role table should not be empty after seeding"

# ============================================================================
# User Seeding Tests

def test_user_seeding(db_session):
    """Test that User table is correctly seeded by seed_data."""
    seed_data(db_session.bind)

    stored_users = db_session.query(User).all()
    assert len(stored_users) > 0, "User table should not be empty after seeding"

def test_passwords_are_hashed(db_session):
    """Test that passwords are stored as bcrypt hashes, not plaintext."""
    seed_data(db_session.bind)
    
    for email, plaintext_password in TEST_CREDENTIALS.items():
        user = db_session.query(User).filter(User.Email == email).first()
        assert user is not None, f"User with email '{email}' should exist"
        
        # Password should NOT be stored as plaintext
        assert user.Password != plaintext_password, \
            f"Password for '{email}' should be hashed, not plaintext"
        
        # Password should be a bcrypt hash (starts with $2b$ or $2a$)
        assert user.Password.startswith('$2'), \
            f"Password for '{email}' should be a bcrypt hash"

def test_passwords_can_be_verified(db_session):
    """Test that stored hashed passwords can be verified against plaintext."""
    seed_data(db_session.bind)
    
    for email, plaintext_password in TEST_CREDENTIALS.items():
        user = db_session.query(User).filter(User.Email == email).first()
        assert user is not None, f"User with email '{email}' should exist"
        
        # Verify the password using bcrypt
        is_valid = bcrypt.checkpw(
            plaintext_password.encode('utf-8'),
            user.Password.encode('utf-8')
        )
        assert is_valid, f"Password verification should succeed for '{email}'"

def test_wrong_password_fails_verification(db_session):
    """Test that incorrect passwords fail verification."""
    seed_data(db_session.bind)
    
    user = db_session.query(User).filter(User.Email == 'admin@warwick.ac.uk').first()
    assert user is not None, "Admin user should exist"
    
    # Try to verify with wrong password
    is_valid = bcrypt.checkpw(
        'wrongpassword'.encode('utf-8'),
        user.Password.encode('utf-8')
    )
    assert not is_valid, "Wrong password should fail verification"

# ============================================================================
# Course Seeding Tests

def test_course_seeding(db_session):
    """Test that Course table is correctly seeded."""
    seed_data(db_session.bind)
    
    courses = db_session.query(Course).all()
    assert len(courses) == 2, "Should create exactly 2 courses"
    
    course_names = [c.Name for c in courses]
    assert "AI Course" in course_names
    assert "Engineering Course" in course_names

# ============================================================================
# Student Seeding Tests

def test_student_seeding(db_session):
    """Test that Student table is correctly seeded."""
    seed_data(db_session.bind)
    
    students = db_session.query(Student).all()
    assert len(students) == 50, "Should create exactly 50 students"
    
    for student in students:
        assert student.First_Name is not None
        assert student.Last_Name is not None
        assert student.Student_UID is not None

# ============================================================================
# Module Seeding Tests

def test_module_seeding(db_session):
    """Test that Module table is correctly seeded and linked to courses."""
    seed_data(db_session.bind)
    
    modules = db_session.query(Module).all()
    assert len(modules) == 12, "Should create exactly 12 modules"
    
    for module in modules:
        assert module.Course_ID is not None
        assert module.Name is not None
        assert module.Weeks in [8, 10, 12]
        assert module.SessionsPerWeek in [1, 2, 3]

# ============================================================================
# StudentCourse Seeding Tests

def test_student_course_linking(db_session):
    """Test that students are correctly linked to courses."""
    seed_data(db_session.bind)
    
    links = db_session.query(StudentCourse).all()
    assert len(links) > 0, "Should create student-course links"
    
    # Verify every student is linked to at least one course
    students = db_session.query(Student).all()
    linked_student_ids = set(l.Student_ID for l in links)
    
    for student in students:
        assert student.Student_ID in linked_student_ids, \
            f"Student {student.Student_ID} should be linked to a course"

# ============================================================================
# Survey Seeding Tests

def test_survey_seeding(db_session):
    """Test that Survey table is correctly seeded."""
    seed_data(db_session.bind)
    
    surveys = db_session.query(Survey).all()
    assert len(surveys) > 0, "Should create surveys"
    
    for survey in surveys:
        assert survey.Student_ID is not None
        assert survey.Date is not None
        assert 1 <= survey.StressLevel <= 5
        assert survey.AvgSleepHours >= 0

# ============================================================================
# Attendance Seeding Tests

def test_attendance_seeding(db_session):
    """Test that Attendance table is correctly seeded."""
    seed_data(db_session.bind)
    
    attendance_records = db_session.query(Attendance).all()
    assert len(attendance_records) > 0, "Should create attendance records"
    
    for record in attendance_records:
        assert record.Module_ID is not None
        assert record.Student_ID is not None
        assert record.Week > 0
        assert record.SessionsAttended >= 0

# ============================================================================
# Assignment Seeding Tests

def test_assignment_seeding(db_session):
    """Test that Assignment table is correctly seeded."""
    seed_data(db_session.bind)
    
    assignments = db_session.query(Assignment).all()
    assert len(assignments) > 0, "Should create assignments"
    
    # Check that we have assignments for modules
    modules = db_session.query(Module).all()
    assigned_module_ids = set(a.Module_ID for a in assignments)
    
    for module in modules:
        assert module.Module_ID in assigned_module_ids, \
            f"Module {module.Module_ID} should have assignments"

# ============================================================================
# AssignmentSubmission Seeding Tests

def test_assignment_submission_seeding(db_session):
    """Test that AssignmentSubmission table is correctly seeded."""
    seed_data(db_session.bind)
    
    submissions = db_session.query(AssignmentSubmission).all()
    assert len(submissions) > 0, "Should create assignment submissions"
    
    for sub in submissions:
        assert sub.Assignment_ID is not None
        assert sub.Student_ID is not None
        assert 0 <= sub.GradePercentage <= 100
        assert sub.SubmittedTime is not None

# ============================================================================
# Negative Tests (Constraints & Integrity)

def test_user_duplicate_email(db_session):
    """Test that creating a user with a duplicate email fails."""
    seed_data(db_session.bind)
    
    # Try to insert a user with an existing email (e.g., admin's email)
    duplicate_user = User(
        Role_ID=1,
        Email='admin@warwick.ac.uk',  # Already exists
        First_Name='Fake',
        Last_Name='Admin',
        Password='somepassword'
    )
    db_session.add(duplicate_user)
    
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()

def test_course_duplicate_name(db_session):
    """Test that creating a course with a duplicate name fails."""
    seed_data(db_session.bind)
    
    # Try to insert a course with an existing name
    duplicate_course = Course(
        User_ID=2,
        Name='AI Course'  # Already exists
    )
    db_session.add(duplicate_course)
    
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()

def test_module_invalid_course_id(db_session):
    """Test that creating a module with a non-existent Course_ID fails."""
    seed_data(db_session.bind)
    
    invalid_module = Module(
        Course_ID=9999,  # Doesn't exist
        Name="Invalid Module",
        Weeks=10,
        SessionsPerWeek=2
    )
    db_session.add(invalid_module)
    
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()

def test_student_course_invalid_fk(db_session):
    """Test that creating a link with invalid Student_ID or Course_ID fails."""
    seed_data(db_session.bind)
    
    # Invalid Student ID
    invalid_link_1 = StudentCourse(
        Course_ID=1,
        Student_ID=9999  # Doesn't exist
    )
    db_session.add(invalid_link_1)
    
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()
    
    # Invalid Course ID
    invalid_link_2 = StudentCourse(
        Course_ID=9999, # Doesn't exist
        Student_ID=1
    )
    db_session.add(invalid_link_2)
    
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()

def test_survey_invalid_student_id(db_session):
    """Test that creating a survey for a non-existent student fails."""
    seed_data(db_session.bind)
    
    invalid_survey = Survey(
        Student_ID=9999,  # Doesn't exist
        StressLevel=3,
        AvgSleepHours=7
    )
    db_session.add(invalid_survey)
    
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()

def test_assignment_missing_fields(db_session):
    """Test that creating an assignment without required fields fails."""
    seed_data(db_session.bind)
    
    # Missing Name
    invalid_assignment = Assignment(
        Module_ID=1,
        Deadline=None # Should fail if nullable=False, also testing missing Name arg
        # Name is missing
    )
    # Note: SQLAlchemy might not check nullable=False until flush/commit
    # But missing python arg for constructor depends on model init, usually we pass kwargs.
    # If we pass explicit None to non-nullable:
    
    invalid_assignment = Assignment(
        Module_ID=1,
        Name=None, # Non-nullable
        Deadline=seed_data.__globals__['get_now']()
    )
    db_session.add(invalid_assignment)
    
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()