from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.models import User


class UserRepo(BaseRepository):
    def __init__(self, session: Session):
        super().__init__(session, User)

    def read(self, User_ID:int):
        return self.get_by_id(User_ID)

    def read_by_email(self, Email:str):
        return self.session.query(User).filter(User.Email==Email).first()

    def list_all(self):
        return self.get_all()
