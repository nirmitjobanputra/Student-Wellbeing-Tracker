from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.models import Role


class RoleRepo(BaseRepository):
    def __init__(self, session: Session):
        super().__init__(session, Role)

    def read(self, Role_ID:int):
        return self.get_by_id(Role_ID)

    def read_by_name(self, Name:str):
        return self.session.query(Role).filter(Role.Name==Name).first()

    def list_all(self):
        return self.get_all()
