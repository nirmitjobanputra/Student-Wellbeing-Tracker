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