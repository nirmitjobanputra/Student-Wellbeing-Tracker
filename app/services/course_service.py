from sqlalchemy.orm import Session
from typing import Optional,List
from app.repositories.course_repo import CourseRepo
from app.models.models import Course

class CourseService:
    def __init__(self, session: Session):
        self.repo = CourseRepo(session)

    def _valid_courseID(self, value:int)->Optional[int]:
        if isinstance(value, int):
            if value >0:
                return value
            else:
                return None
        return None

    def _valid_name(self,value:str) -> Optional[str]:
        if value is None:
            return None
        return value

    def read_course(self, Course_ID:int)->Optional[List[Course]]:
        if self._valid_courseID(Course_ID) is None:
             raise ValueError(f"Invalid Course_ID: {Course_ID!r}")
        course=self.repo.read(Course_ID)
        if course is None:
            raise LookupError(f"Course with id {Course_ID} not found")
        return course

    def read_course_by_name(self, Name:str)->Optional[List[Course]]:
        if self._valid_name(Name) is None:
             raise ValueError(f"Invalid name: {Name!r}")
        course=self.repo.read_by_name(Name)
        if course is None :
            raise LookupError(f"Course with name {Name} not found")
        return course

    def list_course(self)->Course:
        return self.repo.list_all()