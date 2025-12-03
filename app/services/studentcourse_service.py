from sqlalchemy.orm import Session
from typing import Optional, List
from app.repositories.studentcourse_repo import StudentCourseRepo 
from app.models.models import StudentCourse

class StudentCourseService:
    def __init__(self, session: Session):
        self.repo = StudentCourseRepo(session)

    def _valid_StudentCourse_ID(self, value:int)->Optional[int]:
        if isinstance(value,int):
            if value>0:
                return value
            else:
                return None
            return None

    def _valid_Course_ID(self, value:int)->Optional[int]:
        if isinstance(value,int):
            if value>0:
                return value
            else:
                return None
            return None
            
    def _valid_Student_ID(self, value:int)->Optional[int]:
        if isinstance(value,int):
            if value>0:
                return value
            else:
                return None
            return None

    def create_studentcourse(self, Course_ID:int, Student_ID:int)->Optional[int]:
        if self._valid_Course_ID(Course_ID) is None:
            raise ValueError(f"Invalid Course_ID: {Course_ID!r}")
            
        if self._valid_Student_ID(Student_ID) is None:
            raise ValueError(f"Invalid Student_ID: {Student_ID!r}")

        return self.repo.create(Course_ID, Student_ID)
            
    def read_studentcourse(self, StudentCourse_ID:int)->Optional[List[StudentCourse]]:
        if self._valid_StudentCourse_ID(StudentCourse_ID) is None:
            raise ValueError(f"Invalid StudentCourse_ID: {StudentCourse_ID!r}")
            
        studentcourse_read=self.repo.read(StudentCourse_ID)
        if not studentcourse_read  :
            raise LookupError(f"StudentCourse ID {StudentCourse_ID} not found" )
            
        return studentcourse_read

    def read_studentcourse_by_course(self, Course_ID:int)->Optional[List[StudentCourse]]:
        if self._valid_Course_ID(Course_ID) is None:
            raise ValueError(f"Invalid Course_ID: {Course_ID!r}")
            
        studentcourse_read=self.repo.read_by_course(Course_ID)
        if not studentcourse_read  :
            raise LookupError(f"Course ID {Course_ID} not found" )
            
        return studentcourse_read

    def read_studentcourse_by_student(self, Student_ID:int)->Optional[List[StudentCourse]]:
        if self._valid_Student_ID(Student_ID) is None:
            raise ValueError(f"Invalid Student_ID: {Student_ID!r}")
            
        studentcourse_read=self.repo.read_by_student(Student_ID)
        if not studentcourse_read  :
            raise LookupError(f"Student ID {Student_ID} not found" )
            
        return studentcourse_read

    def list_studentcourse(self)->List[StudentCourse]:
        return self.repo.list_all()

    def update_studentcourse(self,StudentCourse_ID:int,Course_ID:int, Student_ID:int)->Optional[int]:
        if self._valid_StudentCourse_ID(StudentCourse_ID) is None:
            raise ValueError(f"Invalid StudentCourse_ID: {StudentCourse_ID!r}")
        
        if self._valid_Course_ID(Course_ID) is None:
            raise ValueError(f"Invalid Course_ID: {Course_ID!r}")
            
        if self._valid_Student_ID(Student_ID) is None:
            raise ValueError(f"Invalid Student_ID: {Student_ID!r}")
            
        studentcourse_up_id=self.repo.update(StudentCourse_ID,Course_ID,Student_ID)
        if not studentcourse_up_id:
            raise LookupError(f"StudentCourse ID {StudentCourse_ID} not found" )

        return studentcourse_up_id

    def delete_studentcourse(self,StudentCourse_ID:int)->Optional[bool]:
        if self._valid_StudentCourse_ID(StudentCourse_ID) is None:
            raise ValueError(f"Invalid StudentCourse_ID: {StudentCourse_ID!r}")

        studentcourse_del=self.repo.delete(StudentCourse_ID)
        if studentcourse_del is False:
            raise LookupError(f"StudentCourse ID {StudentCourse_ID} not found" )

        return studentcourse_del
        