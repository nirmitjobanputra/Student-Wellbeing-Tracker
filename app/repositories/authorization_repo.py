"""
Repository for authorization-related database queries.

This repository handles all database operations needed for authorization checks,
including student existence, course ownership, and enrollment queries.
"""

from typing import List
from sqlalchemy.orm import Session

from app.models.models import Student, StudentCourse, Course, Module


class AuthorizationRepo:
    """Repository for authorization database queries."""

    def __init__(self, session: Session):
        """
        Initialize the authorization repository.

        Args:
            session: SQLAlchemy database session
        """
        self.session = session

    def student_exists(self, student_id: int) -> bool:
        """
        Check if a student exists in the database.

        Args:
            student_id: The ID of the student to check

        Returns:
            True if student exists, False otherwise
        """
        student = self.session.query(Student).filter_by(
            Student_ID=student_id
        ).first()
        return student is not None

    def get_course_ids_by_user_id(self, user_id: int) -> List[int]:
        """
        Get all course IDs owned by a user.

        Args:
            user_id: The ID of the user (course director)

        Returns:
            List of course IDs owned by the user
        """
        courses = self.session.query(Course).filter_by(User_ID=user_id).all()
        return [course.Course_ID for course in courses]

    def is_student_in_courses(
        self, student_id: int, course_ids: List[int]
    ) -> bool:
        """
        Check if a student is enrolled in any of the given courses.

        Args:
            student_id: The ID of the student
            course_ids: List of course IDs to check

        Returns:
            True if student is enrolled in any course, False otherwise
        """
        if not course_ids:
            return False

        enrollment = self.session.query(StudentCourse).filter(
            StudentCourse.Student_ID == student_id,
            StudentCourse.Course_ID.in_(course_ids)
        ).first()

        return enrollment is not None

    def get_all_student_ids(self) -> List[int]:
        """
        Get all student IDs in the database.

        Returns:
            List of all student IDs
        """
        students = self.session.query(Student).all()
        return [s.Student_ID for s in students]

    def get_student_ids_by_course_ids(self, course_ids: List[int]) -> List[int]:
        """
        Get student IDs enrolled in any of the given courses.

        Args:
            course_ids: List of course IDs

        Returns:
            List of student IDs enrolled in those courses
        """
        if not course_ids:
            return []

        enrollments = self.session.query(StudentCourse).filter(
            StudentCourse.Course_ID.in_(course_ids)
        ).all()

        return [e.Student_ID for e in enrollments]

    def get_all_module_ids(self) -> List[int]:
        """
        Get all module IDs in the database.

        Returns:
            List of all module IDs
        """
        modules = self.session.query(Module).all()
        return [m.Module_ID for m in modules]

    def get_module_ids_by_course_ids(self, course_ids: List[int]) -> List[int]:
        """
        Get module IDs for the given courses.

        Args:
            course_ids: List of course IDs

        Returns:
            List of module IDs belonging to those courses
        """
        if not course_ids:
            return []

        modules = self.session.query(Module).filter(
            Module.Course_ID.in_(course_ids)
        ).all()

        return [m.Module_ID for m in modules]
