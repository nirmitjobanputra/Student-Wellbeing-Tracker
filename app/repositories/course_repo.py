from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select
from models.models import Course, Student

class CourseRepo(BaseRepository):
    def __init__(self, session: Session):
        super().__init__(session)


    