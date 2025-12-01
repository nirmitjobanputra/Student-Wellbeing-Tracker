"""
Authorization service for student content access control.

This service provides methods to check user permissions for:
- Accessing student data (view)
- Creating new students
- Modifying existing student data
- Accessing wellbeing data

Role permissions:
- Admin: Full access to all students (create, read, update, delete)
- Course Director: Can access/modify students enrolled in their courses only
- Wellbeing Officer: Read-only access to all students' wellbeing data
"""

from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.models import User, Student, StudentCourse, Course, Module


class AuthorizationService:
    """Service for checking authorization on student content operations."""

    # Role name constants
    ROLE_ADMIN = 'Admin'
    ROLE_AI_DIRECTOR = 'AI Course Director'
    ROLE_ENG_DIRECTOR = 'Engineering Course Director'
    ROLE_WELLBEING = 'Wellbeing Officer'

    def __init__(self, session: Session):
        """
        Initialize the authorization service.

        Args:
            session: SQLAlchemy database session
        """
        self.session = session

    def _get_user_role_name(self, user: Optional[User]) -> Optional[str]:
        """
        Get the role name for a user.

        Args:
            user: The user object (or None if unauthenticated)

        Returns:
            Role name string or None if user is None
        """
        if user is None:
            return None
        return user.role.Name if user.role else None

    def _is_admin(self, user: Optional[User]) -> bool:
        """Check if user has Admin role."""
        return self._get_user_role_name(user) == self.ROLE_ADMIN

    def _is_course_director(self, user: Optional[User]) -> bool:
        """Check if user has any Course Director role."""
        role_name = self._get_user_role_name(user)
        return role_name in (self.ROLE_AI_DIRECTOR, self.ROLE_ENG_DIRECTOR)

    def _is_wellbeing_officer(self, user: Optional[User]) -> bool:
        """Check if user has Wellbeing Officer role."""
        return self._get_user_role_name(user) == self.ROLE_WELLBEING

    def _student_exists(self, student_id: int) -> bool:
        """Check if a student exists in the database."""
        student = self.session.query(Student).filter_by(
            Student_ID=student_id).first()
        return student is not None

    def _is_student_in_user_courses(self, user: User, student_id: int) -> bool:
        """
        Check if a student is enrolled in any course owned by the user.

        Args:
            user: The user (Course Director)
            student_id: The student ID to check

        Returns:
            True if student is in user's courses, False otherwise
        """
        # Get courses owned by this user
        user_courses = self.session.query(
            Course).filter_by(User_ID=user.User_ID).all()
        course_ids = [course.Course_ID for course in user_courses]

        if not course_ids:
            return False

        # Check if student is enrolled in any of these courses
        enrollment = self.session.query(StudentCourse).filter(
            StudentCourse.Student_ID == student_id,
            StudentCourse.Course_ID.in_(course_ids)
        ).first()

        return enrollment is not None

    def can_access_student(self, user: Optional[User], student_id: int) -> bool:
        """
        Check if a user can access (view) a student's data.

        Args:
            user: The authenticated user (or None if unauthenticated)
            student_id: The ID of the student to access

        Returns:
            True if access is allowed, False otherwise
        """
        # Unauthenticated users cannot access any student
        if user is None:
            return False

        # Check if student exists
        if not self._student_exists(student_id):
            return False

        # Admin can access any student
        if self._is_admin(user):
            return True

        # Wellbeing Officer can access any student (read-only)
        if self._is_wellbeing_officer(user):
            return True

        # Course Director can only access students in their courses
        if self._is_course_director(user):
            return self._is_student_in_user_courses(user, student_id)

        # Default deny
        return False

    def can_create_student(self, user: Optional[User]) -> bool:
        """
        Check if a user can create new students.

        Args:
            user: The authenticated user (or None if unauthenticated)

        Returns:
            True if creation is allowed, False otherwise
        """
        # Unauthenticated users cannot create students
        if user is None:
            return False

        # Only Admin can create students
        return self._is_admin(user)

    def can_modify_student(self, user: Optional[User], student_id: int) -> bool:
        """
        Check if a user can modify a student's data.

        Args:
            user: The authenticated user (or None if unauthenticated)
            student_id: The ID of the student to modify

        Returns:
            True if modification is allowed, False otherwise
        """
        # Unauthenticated users cannot modify any student
        if user is None:
            return False

        # Check if student exists
        if not self._student_exists(student_id):
            return False

        # Admin can modify any student
        if self._is_admin(user):
            return True

        # Wellbeing Officer cannot modify students (read-only access)
        if self._is_wellbeing_officer(user):
            return False

        # Course Director can only modify students in their courses
        if self._is_course_director(user):
            return self._is_student_in_user_courses(user, student_id)

        # Default deny
        return False

    def can_access_wellbeing_data(
        self, user: Optional[User], student_id: int
    ) -> bool:
        """
        Check if a user can access a student's wellbeing data (surveys).

        Args:
            user: The authenticated user (or None if unauthenticated)
            student_id: The ID of the student whose wellbeing data to access

        Returns:
            True if access is allowed, False otherwise
        """
        # Unauthenticated users cannot access wellbeing data
        if user is None:
            return False

        # Admin can access all wellbeing data
        if self._is_admin(user):
            return True

        # Wellbeing Officer can access all wellbeing data
        if self._is_wellbeing_officer(user):
            return True

        # Course Director can access wellbeing data for students in their courses
        if self._is_course_director(user):
            return self._is_student_in_user_courses(user, student_id)

        # Default deny
        return False

    def get_accessible_students(self, user: Optional[User]) -> List[int]:
        """
        Get a list of student IDs that the user can access.

        Args:
            user: The authenticated user (or None if unauthenticated)

        Returns:
            List of student IDs the user can access
        """
        # Unauthenticated users get empty list
        if user is None:
            return []

        # Admin and Wellbeing Officer can access all students
        if self._is_admin(user) or self._is_wellbeing_officer(user):
            students = self.session.query(Student).all()
            return [s.Student_ID for s in students]

        # Course Director can only access students in their courses
        if self._is_course_director(user):
            # Get courses owned by this user
            user_courses = self.session.query(Course).filter_by(
                User_ID=user.User_ID
            ).all()
            course_ids = [course.Course_ID for course in user_courses]

            if not course_ids:
                return []

            # Get students enrolled in these courses
            enrollments = self.session.query(StudentCourse).filter(
                StudentCourse.Course_ID.in_(course_ids)
            ).all()

            return [e.Student_ID for e in enrollments]

        # Default empty list
        return []

    def get_accessible_modules(self, user: Optional[User]) -> List[int]:
        """
        Get a list of module IDs that the user can access.

        Args:
            user: The authenticated user (or None if unauthenticated)

        Returns:
            List of module IDs the user can access
        """
        # Unauthenticated users get empty list
        if user is None:
            return []

        # Admin and Wellbeing Officer can access all modules
        if self._is_admin(user) or self._is_wellbeing_officer(user):
            modules = self.session.query(Module).all()
            return [m.Module_ID for m in modules]

        # Course Director can only access modules in their courses
        if self._is_course_director(user):
            # Get courses owned by this user
            user_courses = self.session.query(Course).filter_by(
                User_ID=user.User_ID
            ).all()
            course_ids = [course.Course_ID for course in user_courses]

            if not course_ids:
                return []

            # Get modules in these courses
            modules = self.session.query(Module).filter(
                Module.Course_ID.in_(course_ids)
            ).all()

            return [m.Module_ID for m in modules]

        # Default empty list
        return []
