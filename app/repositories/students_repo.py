from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select
from models.models import Student
from typing import List, Optional

#====================================================================================================================================
# Set up a limit of length to the name inputed
Max_Name_length=30

class StudentsRepo(BaseRepository):
    def __init__(self, session: Session):
        self.model=Student
        super().__init__(session, Student)
        
    # For student, authorization is not necessary, any role is allowed to do CRUD
    #====================================================================================================================================
    #First make sure the name inputed is legal
    def valid_name(self,value:str) -> Optional[str]:
        #as name is empty
        if value is None:
            return None
        #as name is inputed as '' or '  ' or'                      '
        if value.strip()=='':
            return None
        #as name is too long (over 30 characters)
        if len(value)>30:
            return None
        return value
    #Also, make sure the student_id is legal(exist)
    
    #====================================================================================================================================
    #Second, define the creating function
    def create_student_class(self,session, first_name:str, last_name:str)->Optional[int]:
        first=self.valid_name(first_name)
        last=self.valid_name(last_name)
        if first is None or last is None:
            return None
    
        student=Student(First_Name=first, Last_Name=last)
        self.add(student)
        session.refresh(student)
        return student.Student_ID
    #====================================================================================================================================
    #Then, define the reading function
    def read_student_class(self,session, student_id:int)->Optional[str]:
        return self.get_by_id(student_id)
    #====================================================================================================================================
    #Then, define the update function
    def update_student_class(self,session, student_id:int,first_name:str, last_name:str)->Optional[int]:
        #Verify whether id in the table or not
        student_up = read_student(session, student_id)
        if student_up is None:
            return None
        first_up=valid_name(first_name)
        last_up=valid_name(last_name)
        if first_up is None or last_up is None:
            return None
        student_up.First_Name=first_up
        student_up.Last_Name=last_up
        session.commit()
        session.refresh(student_up)
        return student_up.Student_ID
    
    #====================================================================================================================================
    #Finally, we list all the students in the table
    def list_student_class(self,session)->list:
        return self.get_all()

#=====================================================================================================================================
#Below are interfaces to the test_CRUD_Student, which call the function in StudentsRepo class.
def valid_name(value:str) -> Optional[str]:
    #as name is empty
    if value is None:
        return None
    #as name is inputed as '' or '  ' or'                      '
    if value.strip()=='':
        return None
    #as name is too long (over 30 characters)
    if len(value)>30:
        return None
    return value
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

    
    

