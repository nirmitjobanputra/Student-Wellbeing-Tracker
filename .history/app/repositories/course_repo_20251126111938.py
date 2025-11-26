from sqlalchemy.orm import Session
from sqlalchemy import select
from models.models import Course, Student

class CourseRepo:
    def __init__(self, session: Session):
        self.session = session


    