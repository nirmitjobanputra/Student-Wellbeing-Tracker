from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.models import Student, StudentCourse, Course
from typing import List, Optional
# Set up a limit of length to the name inputed
Max_Name_Length=30

class StudentsRepo(BaseRepository):
    def __init__(self, session: Session):
        super().__init__(session, Student)    

    # For student, authorization is not necessary, any role is allowed to do CRU(Not delete), Admin could do delete
    def get_student_full_name_and_coursename_by_id(self, student_id: int) -> Student:
        stmt = (
            select(Student.First_Name, Student.Last_Name, Course.Name.label("Course_Name"))
            .join(StudentCourse, Student.Student_ID == StudentCourse.Student_ID)
            .join(Course, StudentCourse.Course_ID == Course.Course_ID)
            .where(Student.Student_ID == student_id)
        )
        result = self.session.execute(stmt).first()
        return result
    
    # Important refactor: move all the code to service except the CRUD framework in repo
    def create(self, first_name:str, last_name:str)->Optional[int]:
        student=Student(First_Name=first_name.strip(), Last_Name=last_name.strip())
        self.add(student)
        self.session.refresh(student)
        return student.Student_ID
   
    #Then, define the reading function
    def read_by_id(self, student_id:int)->Optional[Student]:
        return self.get_by_id(student_id)
        
    #Then, define the update function
    def update(self, student_id:int,first_name:str, last_name:str)->Optional[int]:
        student_up = self.get_by_id(student_id)
        if student_up is None:
            return None
        student_up.First_Name=first_name.strip()
        student_up.Last_Name=last_name.strip()
        super().update(student_up)
        self.session.refresh(student_up)
        return student_up.Student_ID
    
    # we list all the students in the table
    def list_all_student(self)->list:
        return self.get_all()

    #finally delete the choice student_ID(for Admin only)
    def delete(self, student_id:int)->Optional[int]:
        delstu = self.get_by_id(student_id)
        #if student is not exist, verify here
        if delstu is None:
            return False
        super().delete(delstu)  
        return True
    