from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.models import Student
from typing import List, Optional
# Set up a limit of length to the name inputed
Max_Name_Length=30

class StudentsRepo(BaseRepository):
    def __init__(self, session: Session):
        super().__init__(session, Student)    
    # For student, authorization is not necessary, any role is allowed to do CRU(Not delete)
    
    #First make sure the name inputed is legal
    def _valid_name(self,value:str) -> Optional[str]:
        #as name is empty
        if value is None:
            return None
        #as name is inputed as '' or '  ' or'                      '
        if value.strip()=='':
            return None
        #as name is too long (over 30 characters)
        if len(value)>Max_Name_Length:
            return None
        return value

    #Also verify whether the student id is legal
    def _valid_studentID(self, value:int)->Optional[int]:
        #It won't be empty, or error will be raised
        if isinstance(value,int):
            if value<=0:
                return None
        else:
            return None
        return value
    
    #Second, define the creating function
    def create_student_class(self,session, first_name:str, last_name:str)->Optional[int]:
        if self._valid_name(first_name) is None or self._valid_name(last_name) is None:
            return None
        student=Student(First_Name=first_name.strip(), Last_Name=last_name.strip())
        self.add(student)
        session.refresh(student)
        return student.Student_ID
   
    #Then, define the reading function
    def read_student_class(self,session, student_id:int)->Optional[Student]:
        if self._valid_studentID(student_id) is None:
            return None
        return self.get_by_id(student_id)
        
    #Then, define the update function
    def update_student_class(self,session, student_id:int,first_name:str, last_name:str)->Optional[int]:
        #Verify whether id in the table or not
        if self._valid_studentID(student_id) is None:
            return None
        student_up = read_student(session, student_id)
        if self._valid_name(first_name) is None or self._valid_name(last_name) is None or student_up is None:
            return None
        student_up.First_Name=first_name.strip()
        student_up.Last_Name=last_name.strip()
        session.commit()
        session.refresh(student_up)
        return student_up.Student_ID
    
    #Finally, we list all the students in the table
    def list_student_class(self,session)->list:
        return self.get_all()

#Below are interfaces to the test_CRUD_Student, which call the function in StudentsRepo class.
def create_student(session, first_name:str, last_name:str)->Optional[int]:
    repo=StudentsRepo(session)
    return repo.create_student_class(session,first_name, last_name)
def read_student(session, student_id:int)->Optional[str]:
    repo=StudentsRepo(session)
    return repo.read_student_class(session,student_id)
def update_student(session, student_id:int,first_name:str, last_name:str)->Optional[str]:
    repo=StudentsRepo(session)
    return repo.update_student_class(session, student_id, first_name, last_name)
def list_student(session):
    repo=StudentsRepo(session)
    return repo.list_student_class(session)

    
    

