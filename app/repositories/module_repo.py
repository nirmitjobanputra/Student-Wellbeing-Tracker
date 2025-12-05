from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.models import Module


class ModuleRepo(BaseRepository):
    def __init__(self, session: Session):
        super().__init__(session, Module)

    def read(self, Module_ID:int):
        return self.get_by_id(Module_ID)

    def read_by_name(self, Name:str):
        return self.session.query(Module).filter(Module.Name==Name).first()

    def read_by_course(self, Course_ID:int):
        return self.session.query(Module).filter(Module.Course_ID==Course_ID).all()

    def read_by_week(self, Weeks:int):
        return self.session.query(Module).filter(Module.Weeks==Weeks).all()

    def read_by_sessions(self, SessionsPerWeek:int):
        return self.session.query(Module).filter(Module.SessionsPerWeek==SessionsPerWeek).all()

    def list_all(self):
        return self.get_all()
