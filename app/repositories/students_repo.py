from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select
from models.models import Student
from typing import List, Optional

class StudentsRepo(BaseRepository):
    def __init__(self, session: Session):
        super().__init__(session)

# For student, authorization is not necessary, any role is allowed to do CRUD
 
Max_Name_length=30
#====================================================================================================================================
#First make sure the name inputed is legal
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
#Also, make sure the student_id is legal(exist)
#====================================================================================================================================
#Second, define the creating function
def create_student(session, first_name:str, last_name:str)->Optional[int]:
    first=valid_name(first_name)
    last=valid_name(last_name)
    if first is None or last is None:
        return None

    student=Student(First_Name=first, Last_Name=last)
    session.add(student)
    session.commit()
    session.refresh(student)
    return student.Student_ID
#====================================================================================================================================
#Then, define the reading function
def read_student(session, student_id:int)->Optional[str]:
    return (session.query(Student).filter(Student.Student_ID == student_id).first())
#====================================================================================================================================
#Then, define the update function
def update_student(session, student_id:int,first_name:str, last_name:str)->Optional[str]:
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
#Then, define the delete function
def delete_student(session, student_id:int)->bool:
    #Verify whether id in the table or not
    student_del = read_student(session, student_id)
    if student_del is None:
        return False
    session.delete(student_del)
    session.commit()
    return True
#====================================================================================================================================
#Finally, we list all the students in the table
def list_student(session)->list:
    return session.query(Student).order_by(Student.Student_ID).all()