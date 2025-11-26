from sqlalchemy.orm import Session
from sqlalchemy import select
from models.models import Course, Student

class CourseRepo:
    def __init__(self, session: Session):
        self.session = session

    def get_course_id_and_name_by_id(self, student_id: int):
        stmt = select(Course.Course_ID, Course.Course_Name).where(Course.Course_ID == student_id)
        result = self.session.execute(stmt).one_or_none()
        return result

    