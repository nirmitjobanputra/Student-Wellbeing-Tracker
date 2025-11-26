from sqlalchemy.orm import Session
from sqlalchemy import select
from models.models import StudentCourse

class StudentCourseRepo:
    def __init__(self, session: Session):
        self.session = session


    