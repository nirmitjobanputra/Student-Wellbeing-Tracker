from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.models import Course, Student, StudentCourse


class StudentsRepo(BaseRepository):
    def __init__(self, session: Session):
        super().__init__(session, Student)

    def get_student_full_name_and_coursename_by_id(self, student_id: int) -> Student:
        stmt = (
            select(Student.First_Name, Student.Last_Name, Course.Name.label("Course_Name"))
            .join(StudentCourse, Student.Student_ID == StudentCourse.Student_ID)
            .join(Course, StudentCourse.Course_ID == Course.Course_ID)
            .where(Student.Student_ID == student_id)
        )
        result = self.session.execute(stmt).first()
        return result
    