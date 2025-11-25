from sqlalchemy.orm import Session
from sqlalchemy import select
from models.models import Student

class StudentsRepo:
    def __init__(self, session: Session):
        self.session = session

    def get_student_by_id(self, student_id: int):
        stmt = select(Student).where(Student.Student_ID == student_id)
        result = self.session.execute(stmt).scalar_one_or_none()
        return result

    def create_student(self, first_name: str, last_name: str):
        new_student = Student(First_Name=first_name, Last_Name=last_name)
        self.session.add(new_student)
        self.session.commit()
        self.session.refresh(new_student)
        return new_student