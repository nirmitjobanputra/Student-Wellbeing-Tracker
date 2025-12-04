from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.models import Course


class CourseRepo(BaseRepository):
    def __init__(self, session: Session):
        super().__init__(session, Course)

    def read(self, Course_ID:int):
        return self.get_by_id(Course_ID)

    def read_by_name(self, Name:str):
        return self.session.query(Course).filter(Course.Name==Name).first()

    def list_all(self):
        return self.get_all()
