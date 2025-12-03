from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.models import StudentCourse
from typing import List, Optional

class StudentCourseRepo(BaseRepository):
    def __init__(self, session: Session):
        super().__init__(session, StudentCourse)

    def create(self, Course_ID:int, Student_ID:int)->int:
        studentcourse=StudentCourse(Course_ID=Course_ID, Student_ID=Student_ID)
        self.add(studentcourse)
        self.session.refresh(studentcourse)
        return studentcourse.StudentCourse_ID

    def read(self, StudentCourse_ID:int)->Optional[StudentCourse]:
        return self.get_by_id(StudentCourse_ID)

    def read_by_course(self, Course_ID:int)->List[StudentCourse]:
        return self.session.query(StudentCourse).filter(StudentCourse.Course_ID==Course_ID).all()

    def read_by_student(self, Student_ID:int)->List[StudentCourse]:
        return self.session.query(StudentCourse).filter(StudentCourse.Student_ID==Student_ID).all()
        
    def list_all(self)->List[StudentCourse]:
        return self.get_all()

    def update(self, StudentCourse_ID:int, Course_ID:int, Student_ID:int)->Optional[int]:
        studentcourse_up = self.get_by_id(StudentCourse_ID)
        if studentcourse_up is None:
            return None
        studentcourse_up.Course_ID=Course_ID
        studentcourse_up.Student_ID=Student_ID
        super().update(studentcourse_up)
        self.session.refresh(studentcourse_up)
        return studentcourse_up.StudentCourse_ID

    def delete(self, StudentCourse_ID:int)->Optional[bool]:
        studentcourse=self.get_by_id(StudentCourse_ID)
        if studentcourse is None:
            return False
        super().delete(studentcourse)
        return True

    def get_all(self):
        stmt = select(StudentCourse)
        result = self.session.execute(stmt).scalars().all()
        return result