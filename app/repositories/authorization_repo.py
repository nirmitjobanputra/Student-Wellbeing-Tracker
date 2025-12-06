from typing import List
from sqlalchemy.orm import Session

from app.models.models import Student, StudentCourse, Course, Module


class AuthorizationRepo:
    def __init__(self, session: Session):
        self.session = session

    def student_exists(self, student_id: int) -> bool:
        student = self.session.query(Student).filter_by(
            Student_ID=student_id
        ).first()
        return student is not None

    def get_course_ids_by_user_id(self, user_id: int) -> List[int]:
        courses = self.session.query(Course).filter_by(User_ID=user_id).all()
        return [course.Course_ID for course in courses]

    def is_student_in_courses(self, student_id: int, course_ids: List[int]) -> bool:
        if not course_ids:
            return False

        enrollment = self.session.query(StudentCourse).filter(
            StudentCourse.Student_ID == student_id,
            StudentCourse.Course_ID.in_(course_ids)
        ).first()

        return enrollment is not None

    def get_all_student_ids(self) -> List[int]:
        students = self.session.query(Student).all()
        return [s.Student_ID for s in students]

    def get_student_ids_by_course_ids(self, course_ids: List[int]) -> List[int]:
        if not course_ids:
            return []

        enrollments = self.session.query(StudentCourse).filter(
            StudentCourse.Course_ID.in_(course_ids)
        ).all()

        return [e.Student_ID for e in enrollments]

    def get_all_module_ids(self) -> List[int]:
        modules = self.session.query(Module).all()
        return [m.Module_ID for m in modules]

    def get_module_ids_by_course_ids(self, course_ids: List[int]) -> List[int]:
        if not course_ids:
            return []

        modules = self.session.query(Module).filter(
            Module.Course_ID.in_(course_ids)
        ).all()

        return [m.Module_ID for m in modules]
