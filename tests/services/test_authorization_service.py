"""
TDD tests for authorization service.

These tests verify:
- Authentication (password verification)
- Authorization (access control for students, courses, wellbeing data)
- Credentials configuration generation

Role permissions:
- Admin: Full access to all students (create, read, update, delete)
- Course Director (AI/Engineering): Can access/modify students enrolled in their courses only
- Wellbeing Officer: Read-only access to student wellbeing data (surveys)
"""

from app.services.authorization_service import AuthorizationService
from app.enums.user_role import UserRole
from app.models.models import (
    Base, Role, User, Student, Course, StudentCourse, Survey
)
from seed_db import TEST_CREDENTIALS
import sys
import os
import pytest
import bcrypt
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

# Add parent directory to path
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(root_dir)


def hash_password(password: str) -> str:
    """Helper to hash password for fixtures."""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


# Fixtures
@pytest.fixture
def db_session():
    # Create an in-memory SQLite database session for testing.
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
def roles(db_session):
    # Create all roles in the system.
    admin_role = Role(Role_ID=1, Name=UserRole.ADMIN.value)
    ai_director_role = Role(Role_ID=2, Name=UserRole.AI_COURSE_DIRECTOR.value)
    eng_director_role = Role(
        Role_ID=3, Name=UserRole.ENGINEERING_COURSE_DIRECTOR.value)
    wellbeing_role = Role(Role_ID=4, Name=UserRole.WELLBEING_OFFICER.value)

    db_session.add_all([admin_role, ai_director_role,
                       eng_director_role, wellbeing_role])
    db_session.commit()

    return {
        'admin': admin_role,
        'ai_director': ai_director_role,
        'eng_director': eng_director_role,
        'wellbeing': wellbeing_role
    }


@pytest.fixture
def admin_user(db_session, roles):
    # Create an admin user.
    email = 'admin@university.edu'
    # Use TEST_CREDENTIALS password if email matches, else default
    password = TEST_CREDENTIALS.get(email, 'admin123') 
    
    # For the tests that iterate TEST_CREDENTIALS, we need users with those specific emails
    # Let's override this fixture logic slightly to align with TEST_CREDENTIALS emails if needed
    # But for now, let's just create the user.
    
    user = User(
        User_ID=1,
        Role_ID=roles['admin'].Role_ID,
        Email=email,
        First_Name='Admin',
        Last_Name='User',
        Password=hash_password(password)
    )
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture
def seeded_users(db_session, roles):
    """Create users matching TEST_CREDENTIALS for authentication tests."""
    users = []
    
    # Admin
    admin = User(
        User_ID=10, # Create different IDs to avoid conflict if other fixtures used
        Role_ID=roles['admin'].Role_ID,
        Email='admin@warwick.ac.uk',
        First_Name='Alice',
        Last_Name='Admin',
        Password=hash_password(TEST_CREDENTIALS['admin@warwick.ac.uk'])
    )
    users.append(admin)
    
    # AI Director
    ai_dir = User(
        User_ID=11,
        Role_ID=roles['ai_director'].Role_ID,
        Email='ai.director@warwick.ac.uk',
        First_Name='David',
        Last_Name='AI-Director',
        Password=hash_password(TEST_CREDENTIALS['ai.director@warwick.ac.uk'])
    )
    users.append(ai_dir)

    # Eng Director
    eng_dir = User(
        User_ID=12,
        Role_ID=roles['eng_director'].Role_ID,
        Email='eng.director@warwick.ac.uk',
        First_Name='Emma',
        Last_Name='Eng-Director',
        Password=hash_password(TEST_CREDENTIALS['eng.director@warwick.ac.uk'])
    )
    users.append(eng_dir)

    # Wellbeing
    wellbeing = User(
        User_ID=13,
        Role_ID=roles['wellbeing'].Role_ID,
        Email='wellbeing@warwick.ac.uk',
        First_Name='William',
        Last_Name='Wellbeing',
        Password=hash_password(TEST_CREDENTIALS['wellbeing@warwick.ac.uk'])
    )
    users.append(wellbeing)
    
    db_session.add_all(users)
    db_session.commit()
    return users


@pytest.fixture
def ai_course_director(db_session, roles):
    # Create an AI Course Director user.
    user = User(
        User_ID=2,
        Role_ID=roles['ai_director'].Role_ID,
        Email='ai.director@university.edu',
        First_Name='AI',
        Last_Name='Director',
        Password=hash_password('director123')
    )
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture
def eng_course_director(db_session, roles):
    # Create an Engineering Course Director user.
    user = User(
        User_ID=3,
        Role_ID=roles['eng_director'].Role_ID,
        Email='eng.director@university.edu',
        First_Name='Engineering',
        Last_Name='Director',
        Password=hash_password('director123')
    )
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture
def wellbeing_officer(db_session, roles):
    # Create a Wellbeing Officer user.
    user = User(
        User_ID=4,
        Role_ID=roles['wellbeing'].Role_ID,
        Email='wellbeing@university.edu',
        First_Name='Wellbeing',
        Last_Name='Officer',
        Password=hash_password('wellbeing123')
    )
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture
def ai_course(db_session, ai_course_director):
    # Create an AI course owned by the AI Course Director.
    course = Course(
        Course_ID=1,
        User_ID=ai_course_director.User_ID,
        Name='Applied AI'
    )
    db_session.add(course)
    db_session.commit()
    return course


@pytest.fixture
def eng_course(db_session, eng_course_director):
    # Create an Engineering course owned by the Engineering Course Director.
    course = Course(
        Course_ID=2,
        User_ID=eng_course_director.User_ID,
        Name='Software Engineering'
    )
    db_session.add(course)
    db_session.commit()
    return course


@pytest.fixture
def ai_student(db_session, ai_course):
    # Create a student enrolled in the AI course.
    student = Student(
        Student_ID=1,
        First_Name='Alice',
        Last_Name='AI'
    )
    db_session.add(student)
    db_session.commit()

    enrollment = StudentCourse(
        StudentCourse_ID=1,
        Course_ID=ai_course.Course_ID,
        Student_ID=student.Student_ID
    )
    db_session.add(enrollment)
    db_session.commit()

    return student


@pytest.fixture
def eng_student(db_session, eng_course):
    # Create a student enrolled in the Engineering course.
    student = Student(
        Student_ID=2,
        First_Name='Bob',
        Last_Name='Engineer'
    )
    db_session.add(student)
    db_session.commit()

    enrollment = StudentCourse(
        StudentCourse_ID=2,
        Course_ID=eng_course.Course_ID,
        Student_ID=student.Student_ID
    )
    db_session.add(enrollment)
    db_session.commit()

    return student


@pytest.fixture
def student_with_survey(db_session, ai_student):
    # Add a wellbeing survey for the AI student.
    survey = Survey(
        Survey_ID=1,
        Student_ID=ai_student.Student_ID,
        StressLevel=5,
        AvgSleepHours=7
    )
    db_session.add(survey)
    db_session.commit()
    return ai_student


@pytest.fixture
def auth_service(db_session):
    # Create an AuthorizationService instance.
    return AuthorizationService(db_session)


class TestAuthorizationService:
    
    # ============================================================================
    # Authentication Tests (Ported)
    # ============================================================================

    def test_correct_credentials_return_user_role(self, auth_service, seeded_users):
        """Test that correct credentials return the user's role."""
        # Test each user with correct credentials
        expected_roles = {
            'admin@warwick.ac.uk': 'Admin',
            'ai.director@warwick.ac.uk': 'AI Course Director',
            'eng.director@warwick.ac.uk': 'Engineering Course Director',
            'wellbeing@warwick.ac.uk': 'Wellbeing Officer'
        }

        for email, expected_role in expected_roles.items():
            password = TEST_CREDENTIALS[email]

            # Verify password is correct
            is_valid = auth_service.verify_password(email, password)
            assert is_valid is True, f"Password should be valid for '{email}'"

            # Get role after successful authentication
            role = auth_service.get_user_role(email)
            assert role == expected_role, f"Role should be '{expected_role}' for '{email}'"

    def test_incorrect_password_fails_authentication(self, auth_service, seeded_users):
        """Test that incorrect password fails authentication."""
        is_valid = auth_service.verify_password(
            'admin@warwick.ac.uk', 'wrongpassword')
        assert is_valid is False, "Authentication should fail with wrong password"

    def test_nonexistent_user_fails_authentication(self, auth_service):
        """Test that non-existent user fails authentication."""
        is_valid = auth_service.verify_password(
            'fake@warwick.ac.uk', 'anypassword')
        assert is_valid is False, "Authentication should fail for non-existent user"

    def test_nonexistent_user_returns_no_role(self, auth_service):
        """Test that non-existent user returns None for role."""
        role = auth_service.get_user_role('fake@warwick.ac.uk')
        assert role is None, "Role should be None for non-existent user"

    # ============================================================================
    # Credentials Config Tests (Ported)
    # ============================================================================

    def test_credentials_config_contains_all_users(self, auth_service, seeded_users):
        """Test that credentials config contains all seeded users."""
        config = auth_service.build_credentials_config()

        assert 'usernames' in config

        for email in TEST_CREDENTIALS.keys():
            assert email in config['usernames'], f"User '{email}' should be in credentials config"

    def test_credentials_config_includes_roles(self, auth_service, seeded_users):
        """Test that credentials config includes user roles."""
        config = auth_service.build_credentials_config()

        # Check admin user has correct role in config
        admin_config = config['usernames']['admin@warwick.ac.uk']
        assert 'roles' in admin_config
        assert 'Admin' in admin_config['roles']

    def test_credentials_config_passwords_are_hashed(self, auth_service, seeded_users):
        """Test that passwords in config are hashed, not plaintext."""
        config = auth_service.build_credentials_config()

        for email, plaintext in TEST_CREDENTIALS.items():
            stored_password = config['usernames'][email]['password']
            assert stored_password != plaintext, f"Password for '{email}' should be hashed"
            assert stored_password.startswith(
                '$2'), f"Password should be bcrypt hash"

    # ============================================================================
    # Student Access Authorization
    # ============================================================================

    def test_admin_can_access_any_student(
        self, auth_service, admin_user, ai_student, eng_student
    ):
        # Admin should have access to all students regardless of course enrollment.
        assert auth_service.can_access_student(
            admin_user, ai_student.Student_ID) is True
        assert auth_service.can_access_student(
            admin_user, eng_student.Student_ID) is True

    def test_course_director_can_access_student_in_their_course(
        self, auth_service, ai_course_director, ai_student
    ):
        # Course Director should access students enrolled in their course.
        assert auth_service.can_access_student(
            ai_course_director, ai_student.Student_ID
        ) is True

    def test_course_director_cannot_access_student_in_other_course(
        self, auth_service, ai_course_director, eng_student
    ):
        # Course Director should NOT access students in other directors' courses.
        assert auth_service.can_access_student(
            ai_course_director, eng_student.Student_ID
        ) is False

    def test_eng_director_can_access_own_course_student(
        self, auth_service, eng_course_director, eng_student
    ):
        # Engineering Director should access students in their course.
        assert auth_service.can_access_student(
            eng_course_director, eng_student.Student_ID
        ) is True

    def test_eng_director_cannot_access_ai_course_student(
        self, auth_service, eng_course_director, ai_student
    ):
        # Engineering Director should NOT access AI course students.
        assert auth_service.can_access_student(
            eng_course_director, ai_student.Student_ID
        ) is False

    def test_wellbeing_officer_can_access_any_student(
        self, auth_service, wellbeing_officer, ai_student, eng_student
    ):
        # Wellbeing Officer should have read access to all students for wellbeing data.
        assert auth_service.can_access_student(
            wellbeing_officer, ai_student.Student_ID
        ) is True
        assert auth_service.can_access_student(
            wellbeing_officer, eng_student.Student_ID
        ) is True

    def test_unauthenticated_user_cannot_access_student(
        self, auth_service, ai_student
    ):
        # Unauthenticated user (None) should not access any student.
        assert auth_service.can_access_student(
            None, ai_student.Student_ID) is False

    def test_access_nonexistent_student_returns_false(
        self, auth_service, admin_user
    ):
        # Accessing a non-existent student should return False.
        assert auth_service.can_access_student(admin_user, 9999) is False

    # ============================================================================
    # Student Creation Authorization
    # ============================================================================

    def test_admin_can_create_student(self, auth_service, admin_user):
        # Admin should be able to create new students.
        assert auth_service.can_create_student(admin_user) is True

    def test_course_director_cannot_create_student(
        self, auth_service, ai_course_director, eng_course_director
    ):
        # Course Directors should NOT be able to create new students.
        assert auth_service.can_create_student(ai_course_director) is False
        assert auth_service.can_create_student(eng_course_director) is False

    def test_wellbeing_officer_cannot_create_student(
        self, auth_service, wellbeing_officer
    ):
        # Wellbeing Officer should NOT be able to create students.
        assert auth_service.can_create_student(wellbeing_officer) is False

    def test_unauthenticated_user_cannot_create_student(self, auth_service):
        # Unauthenticated user should NOT be able to create students.
        assert auth_service.can_create_student(None) is False

    # ============================================================================
    # Student Modification Authorization
    # ============================================================================

    def test_admin_can_modify_any_student(
        self, auth_service, admin_user, ai_student, eng_student
    ):
        # Admin should be able to modify any student.
        assert auth_service.can_modify_student(
            admin_user, ai_student.Student_ID) is True
        assert auth_service.can_modify_student(
            admin_user, eng_student.Student_ID) is True

    def test_course_director_can_modify_own_course_student(
        self, auth_service, ai_course_director, ai_student
    ):
        # Course Director should modify students in their course.
        assert auth_service.can_modify_student(
            ai_course_director, ai_student.Student_ID
        ) is True

    def test_course_director_cannot_modify_other_course_student(
        self, auth_service, ai_course_director, eng_student
    ):
        # Course Director should NOT modify students in other courses.
        assert auth_service.can_modify_student(
            ai_course_director, eng_student.Student_ID
        ) is False

    def test_eng_director_can_modify_own_course_student(
        self, auth_service, eng_course_director, eng_student
    ):
        # Engineering Director should modify their course's students.
        assert auth_service.can_modify_student(
            eng_course_director, eng_student.Student_ID
        ) is True

    def test_eng_director_cannot_modify_ai_course_student(
        self, auth_service, eng_course_director, ai_student
    ):
        # Engineering Director should NOT modify AI course students.
        assert auth_service.can_modify_student(
            eng_course_director, ai_student.Student_ID
        ) is False

    def test_wellbeing_officer_cannot_modify_student(
        self, auth_service, wellbeing_officer, ai_student
    ):
        # Wellbeing Officer should NOT modify student data (read-only access).
        assert auth_service.can_modify_student(
            wellbeing_officer, ai_student.Student_ID
        ) is False

    def test_unauthenticated_user_cannot_modify_student(
        self, auth_service, ai_student
    ):
        # Unauthenticated user should NOT modify any student.
        assert auth_service.can_modify_student(
            None, ai_student.Student_ID) is False

    def test_modify_nonexistent_student_returns_false(
        self, auth_service, admin_user
    ):
        # Modifying a non-existent student should return False.
        assert auth_service.can_modify_student(admin_user, 9999) is False

    # ============================================================================
    # Wellbeing Data Access Authorization
    # ============================================================================

    def test_admin_can_access_wellbeing_data(
        self, auth_service, admin_user, student_with_survey
    ):
        # Admin should access student wellbeing data.
        assert auth_service.can_access_wellbeing_data(
            admin_user, student_with_survey.Student_ID
        ) is True

    def test_wellbeing_officer_can_access_any_wellbeing_data(
        self, auth_service, wellbeing_officer, student_with_survey
    ):
        # Wellbeing Officer should access wellbeing data for all students.
        assert auth_service.can_access_wellbeing_data(
            wellbeing_officer, student_with_survey.Student_ID
        ) is True

    def test_course_director_can_access_own_student_wellbeing_data(
        self, auth_service, ai_course_director, student_with_survey
    ):
        # Course Director should access wellbeing data for their course's students.
        assert auth_service.can_access_wellbeing_data(
            ai_course_director, student_with_survey.Student_ID
        ) is True

    def test_course_director_cannot_access_other_student_wellbeing_data(
        self, auth_service, eng_course_director, student_with_survey
    ):
        # Course Director should NOT access wellbeing data for other courses' students.
        assert auth_service.can_access_wellbeing_data(
            eng_course_director, student_with_survey.Student_ID
        ) is False

    def test_unauthenticated_cannot_access_wellbeing_data(
        self, auth_service, student_with_survey
    ):
        # Unauthenticated user should NOT access wellbeing data.
        assert auth_service.can_access_wellbeing_data(
            None, student_with_survey.Student_ID
        ) is False

    # ============================================================================
    # Get Accessible Students
    # ============================================================================

    def test_admin_gets_all_students(
        self, auth_service, admin_user, ai_student, eng_student
    ):
        # Admin should get all students.
        accessible = auth_service.get_accessible_students(admin_user)
        assert ai_student.Student_ID in accessible
        assert eng_student.Student_ID in accessible

    def test_course_director_gets_only_own_course_students(
        self, auth_service, ai_course_director, ai_student, eng_student
    ):
        # Course Director should only get students from their courses.
        accessible = auth_service.get_accessible_students(ai_course_director)
        assert ai_student.Student_ID in accessible
        assert eng_student.Student_ID not in accessible

    def test_wellbeing_officer_gets_all_students(
        self, auth_service, wellbeing_officer, ai_student, eng_student
    ):
        # Wellbeing Officer should get all students (read access).
        accessible = auth_service.get_accessible_students(wellbeing_officer)
        assert ai_student.Student_ID in accessible
        assert eng_student.Student_ID in accessible

    def test_unauthenticated_gets_empty_list(self, auth_service, ai_student):
        # Unauthenticated user should get empty list.
        accessible = auth_service.get_accessible_students(None)
        assert accessible == []
