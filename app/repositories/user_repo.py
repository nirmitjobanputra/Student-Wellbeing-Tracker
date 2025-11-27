from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.models import User


class UserRepo(BaseRepository):
    def __init__(self, session: Session):
        super().__init__(session, User)
