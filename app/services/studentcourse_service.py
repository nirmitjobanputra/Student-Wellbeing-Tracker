from sqlalchemy.orm import Session
from typing import Optional, List
from app.repositories.studentcourse_repo import StudentCourseRepo 
from app.models.models import StudentCourse

class StudentCourseService:
    def __init__(self, session: Session):
        self.repo = StudentCourseRepo(session)

    def create_studentcourse(self, Course_ID:int, Student_ID:int)->Optional[int]:
        pass
            
    def read_studentcourse(self, StudentCourse_ID:int)->Optional[List[StudentCourse]]:
        pass

    def read_studentcourse_by_course(self, Course_ID:int)->Optional[List[StudentCourse]]:
        pass

    def read_studentcourse_by_student(self, Student_ID:int)->Optional[List[StudentCourse]]:
        pass

    def list_studentcourse(self)->List[StudentCourse]:
        pass

    def update_studentcourse(self,StudentCourse_ID:int,Course_ID:int, Student_ID:int)->Optional[int]:
        pass

    def delete_studentcourse(self,StudentCourse_ID:int)->Optional[bool]:
        pass
        