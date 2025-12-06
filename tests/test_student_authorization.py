"""
TDD tests for student content authorization.

These tests verify that proper authorization checks are performed when:
- Accessing student data (view)
- Creating new students
- Modifying existing student data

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
import sys
import os
import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

# Add parent directory to path
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(root_dir)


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
    user = User(
        User_ID=1,
        Role_ID=roles['admin'].Role_ID,
        Email='admin@university.edu',
        First_Name='Admin',
        Last_Name='User',
        Password='hashed_password'
    )
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture
def ai_course_director(db_session, roles):
    # Create an AI Course Director user.
    user = User(
        User_ID=2,
        Role_ID=roles['ai_director'].Role_ID,
        Email='ai.director@university.edu',
        First_Name='AI',
        Last_Name='Director',
        Password='hashed_password'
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
        Password='hashed_password'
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
        Password='hashed_password'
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


# Tests: Student Access Authorization
class TestStudentAccessAuthorization:
    # Tests for can_access_student() method.

    def test_admin_can_access_any_student(
        self, auth_service, admin_user, ai_student, eng_student
    ):
        # Admin should have access to all students regardless of course enrollment.
        # Given: An admin user and students in different courses
        # When: Admin tries to access any student
        # Then: Access should be granted
        assert auth_service.can_access_student(
            admin_user, ai_student.Student_ID) is True
        assert auth_service.can_access_student(
            admin_user, eng_student.Student_ID) is True

    def test_course_director_can_access_student_in_their_course(
        self, auth_service, ai_course_director, ai_student
    ):
        # Course Director should access students enrolled in their course.
        # Given: AI Course Director and a student enrolled in AI course
        # When: Director tries to access the student
        # Then: Access should be granted
        assert auth_service.can_access_student(
            ai_course_director, ai_student.Student_ID
        ) is True

    def test_course_director_cannot_access_student_in_other_course(
        self, auth_service, ai_course_director, eng_student
    ):
        # Course Director should NOT access students in other directors' courses.
        # Given: AI Course Director and a student in Engineering course
        # When: AI Director tries to access the Engineering student
        # Then: Access should be denied
        assert auth_service.can_access_student(
            ai_course_director, eng_student.Student_ID
        ) is False

    def test_eng_director_can_access_own_course_student(
        self, auth_service, eng_course_director, eng_student
    ):
        # Engineering Director should access students in their course.
        # Given: Engineering Course Director and student in their course
        # When: Director tries to access the student
        # Then: Access should be granted
        assert auth_service.can_access_student(
            eng_course_director, eng_student.Student_ID
        ) is True

    def test_eng_director_cannot_access_ai_course_student(
        self, auth_service, eng_course_director, ai_student
    ):
        # Engineering Director should NOT access AI course students.
        # Given: Engineering Director and AI course student
        # When: Engineering Director tries to access AI student
        # Then: Access should be denied
        assert auth_service.can_access_student(
            eng_course_director, ai_student.Student_ID
        ) is False

    def test_wellbeing_officer_can_access_any_student(
        self, auth_service, wellbeing_officer, ai_student, eng_student
    ):
        # Wellbeing Officer should have read access to all students for wellbeing data.
        # Given: Wellbeing Officer and students in different courses
        # When: Officer tries to access any student
        # Then: Access should be granted (read-only)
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
        # Given: No authenticated user (None)
        # When: Trying to access a student
        # Then: Access should be denied
        assert auth_service.can_access_student(
            None, ai_student.Student_ID) is False

    def test_access_nonexistent_student_returns_false(
        self, auth_service, admin_user
    ):
        # Accessing a non-existent student should return False.
        # Given: An admin user and non-existent student ID
        # When: Admin tries to access non-existent student
        # Then: Should return False (not raise exception)
        assert auth_service.can_access_student(admin_user, 9999) is False


# Tests: Student Creation Authorization
class TestStudentCreationAuthorization:
    # Tests for can_create_student() method.

    def test_admin_can_create_student(self, auth_service, admin_user):
        # Admin should be able to create new students.
        # Given: An admin user
        # When: Admin tries to create a student
        # Then: Permission should be granted
        assert auth_service.can_create_student(admin_user) is True

    def test_course_director_cannot_create_student(
        self, auth_service, ai_course_director, eng_course_director
    ):
        # Course Directors should NOT be able to create new students.
        # Given: Course Directors
        # When: They try to create a student
        # Then: Permission should be denied
        assert auth_service.can_create_student(ai_course_director) is False
        assert auth_service.can_create_student(eng_course_director) is False

    def test_wellbeing_officer_cannot_create_student(
        self, auth_service, wellbeing_officer
    ):
        # Wellbeing Officer should NOT be able to create students.
        # Given: Wellbeing Officer
        # When: Officer tries to create a student
        # Then: Permission should be denied
        assert auth_service.can_create_student(wellbeing_officer) is False

    def test_unauthenticated_user_cannot_create_student(self, auth_service):
        # Unauthenticated user should NOT be able to create students.
        # Given: No authenticated user (None)
        # When: Trying to create a student
        # Then: Permission should be denied
        assert auth_service.can_create_student(None) is False


# Tests: Student Modification Authorization
class TestStudentModificationAuthorization:
    # Tests for can_modify_student() method.

    def test_admin_can_modify_any_student(
        self, auth_service, admin_user, ai_student, eng_student
    ):
        # Admin should be able to modify any student.
        # Given: Admin user and students in different courses
        # When: Admin tries to modify any student
        # Then: Permission should be granted
        assert auth_service.can_modify_student(
            admin_user, ai_student.Student_ID) is True
        assert auth_service.can_modify_student(
            admin_user, eng_student.Student_ID) is True

    def test_course_director_can_modify_own_course_student(
        self, auth_service, ai_course_director, ai_student
    ):
        # Course Director should modify students in their course.
        # Given: AI Course Director and student in their course
        # When: Director tries to modify the student
        # Then: Permission should be granted
        assert auth_service.can_modify_student(
            ai_course_director, ai_student.Student_ID
        ) is True

    def test_course_director_cannot_modify_other_course_student(
        self, auth_service, ai_course_director, eng_student
    ):
        # Course Director should NOT modify students in other courses.
        # Given: AI Course Director and student in Engineering course
        # When: AI Director tries to modify the Engineering student
        # Then: Permission should be denied
        assert auth_service.can_modify_student(
            ai_course_director, eng_student.Student_ID
        ) is False

    def test_eng_director_can_modify_own_course_student(
        self, auth_service, eng_course_director, eng_student
    ):
        # Engineering Director should modify their course's students.
        # Given: Engineering Director and their course's student
        # When: Director tries to modify the student
        # Then: Permission should be granted
        assert auth_service.can_modify_student(
            eng_course_director, eng_student.Student_ID
        ) is True

    def test_eng_director_cannot_modify_ai_course_student(
        self, auth_service, eng_course_director, ai_student
    ):
        # Engineering Director should NOT modify AI course students.
        # Given: Engineering Director and AI course student
        # When: Director tries to modify the student
        # Then: Permission should be denied
        assert auth_service.can_modify_student(
            eng_course_director, ai_student.Student_ID
        ) is False

    def test_wellbeing_officer_cannot_modify_student(
        self, auth_service, wellbeing_officer, ai_student
    ):
        # Wellbeing Officer should NOT modify student data (read-only access).
        # Given: Wellbeing Officer and any student
        # When: Officer tries to modify the student
        # Then: Permission should be denied
        assert auth_service.can_modify_student(
            wellbeing_officer, ai_student.Student_ID
        ) is False

    def test_unauthenticated_user_cannot_modify_student(
        self, auth_service, ai_student
    ):
        # Unauthenticated user should NOT modify any student.
        # Given: No authenticated user (None)
        # When: Trying to modify a student
        # Then: Permission should be denied
        assert auth_service.can_modify_student(
            None, ai_student.Student_ID) is False

    def test_modify_nonexistent_student_returns_false(
        self, auth_service, admin_user
    ):
        # Modifying a non-existent student should return False.
        # Given: Admin user and non-existent student ID
        # When: Admin tries to modify non-existent student
        # Then: Should return False
        assert auth_service.can_modify_student(admin_user, 9999) is False


# Tests: Wellbeing Data Access Authorization
class TestWellbeingDataAccessAuthorization:
    # Tests for can_access_wellbeing_data() method.

    def test_admin_can_access_wellbeing_data(
        self, auth_service, admin_user, student_with_survey
    ):
        # Admin should access student wellbeing data.
        # Given: Admin and student with survey data
        # When: Admin tries to access wellbeing data
        # Then: Access should be granted
        assert auth_service.can_access_wellbeing_data(
            admin_user, student_with_survey.Student_ID
        ) is True

    def test_wellbeing_officer_can_access_any_wellbeing_data(
        self, auth_service, wellbeing_officer, student_with_survey
    ):
        # Wellbeing Officer should access wellbeing data for all students.
        # Given: Wellbeing Officer and student with survey
        # When: Officer tries to access wellbeing data
        # Then: Access should be granted
        assert auth_service.can_access_wellbeing_data(
            wellbeing_officer, student_with_survey.Student_ID
        ) is True

    def test_course_director_can_access_own_student_wellbeing_data(
        self, auth_service, ai_course_director, student_with_survey
    ):
        # Course Director should access wellbeing data for their course's students.
        # Given: AI Director and student in AI course with survey
        # When: Director tries to access wellbeing data
        # Then: Access should be granted
        assert auth_service.can_access_wellbeing_data(
            ai_course_director, student_with_survey.Student_ID
        ) is True

    def test_course_director_cannot_access_other_student_wellbeing_data(
        self, auth_service, eng_course_director, student_with_survey
    ):
        # Course Director should NOT access wellbeing data for other courses' students.
        # Given: Engineering Director and AI course student with survey
        # When: Director tries to access wellbeing data
        # Then: Access should be denied
        assert auth_service.can_access_wellbeing_data(
            eng_course_director, student_with_survey.Student_ID
        ) is False

    def test_unauthenticated_cannot_access_wellbeing_data(
        self, auth_service, student_with_survey
    ):
        # Unauthenticated user should NOT access wellbeing data.
        # Given: No authenticated user
        # When: Trying to access wellbeing data
        # Then: Access should be denied
        assert auth_service.can_access_wellbeing_data(
            None, student_with_survey.Student_ID
        ) is False


# Tests: Get Accessible Students
class TestGetAccessibleStudents:
    # Tests for get_accessible_students() method - returns list of student IDs user can access.

    def test_admin_gets_all_students(
        self, auth_service, admin_user, ai_student, eng_student
    ):
        # Admin should get all students.
        # Given: Admin and students in different courses
        # When: Getting accessible students
        # Then: All students should be returned
        accessible = auth_service.get_accessible_students(admin_user)
        assert ai_student.Student_ID in accessible
        assert eng_student.Student_ID in accessible

    def test_course_director_gets_only_own_course_students(
        self, auth_service, ai_course_director, ai_student, eng_student
    ):
        # Course Director should only get students from their courses.
        # Given: AI Director and students in both courses
        # When: Getting accessible students
        # Then: Only AI course student should be returned
        accessible = auth_service.get_accessible_students(ai_course_director)
        assert ai_student.Student_ID in accessible
        assert eng_student.Student_ID not in accessible

    def test_wellbeing_officer_gets_all_students(
        self, auth_service, wellbeing_officer, ai_student, eng_student
    ):
        # Wellbeing Officer should get all students (read access).
        # Given: Wellbeing Officer and students
        # When: Getting accessible students
        # Then: All students should be returned
        accessible = auth_service.get_accessible_students(wellbeing_officer)
        assert ai_student.Student_ID in accessible
        assert eng_student.Student_ID in accessible

    def test_unauthenticated_gets_empty_list(self, auth_service, ai_student):
        # Unauthenticated user should get empty list.
        # Given: No authenticated user
        # When: Getting accessible students
        # Then: Empty list should be returned
        accessible = auth_service.get_accessible_students(None)
        assert accessible == []
