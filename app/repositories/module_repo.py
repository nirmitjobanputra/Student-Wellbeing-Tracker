from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.models import Module


class ModuleRepo(BaseRepository):
    def __init__(self, session: Session):
        super().__init__(session, Module)

    def get_sessions_count_by_module_id(self, module_id: int):
        stmt = select(Module.Weeks, Module.SessionsPerWeek).where(Module.Module_ID == module_id)
        result = self.session.execute(stmt).first()
        return result
      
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
