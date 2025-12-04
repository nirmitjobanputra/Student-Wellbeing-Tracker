from sqlalchemy.orm import Session
from typing import Optional,List
from app.repositories.user_repo import UserRepo
from app.models.models import User

class UserService:
    def __init__(self, session: Session):
        self.repo = UserRepo(session)

    def _valid_userID(self, value:int)->Optional[int]:
        if isinstance(value, int):
            if value >0:
                return value
            else:
                return None
        return None

    def _valid_email(self,value:str) -> Optional[str]:
        if value is None:
            return None
        return value

    def read_user(self, User_ID:int)->Optional[List[User]]:
        if self._valid_userID(User_ID) is None:
             raise ValueError(f"Invalid User_ID: {User_ID!r}")
        user=self.repo.read(User_ID)
        if user is None:
            raise LookupError(f"User with id {User_ID} not found")
        return user

    def read_user_by_email(self, Email:str)->Optional[List[User]]:
        if self._valid_email(Email) is None:
             raise ValueError(f"Invalid email: {Email!r}")
        user=self.repo.read_by_email(Email)
        if user is None :
            raise LookupError(f"User with email {Email} not found")
        return user

    def list_user(self)->User:
        return self.repo.list_all()