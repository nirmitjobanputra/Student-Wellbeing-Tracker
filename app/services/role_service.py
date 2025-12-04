from sqlalchemy.orm import Session
from typing import Optional,List
from app.repositories.role_repo import RoleRepo
from app.models.models import Role

class RoleService:
    def __init__(self, session: Session):
        self.repo = RoleRepo(session)

    def _valid_roleID(self, value:int)->Optional[int]:
        if isinstance(value, int):
            if value >0:
                return value
            else:
                return None
        return None

    def _valid_name(self,value:str) -> Optional[str]:
        if value is None:
            return None
        return value

    def read_role(self, Role_ID:int)->Optional[List[Role]]:
        if self._valid_roleID(Role_ID) is None:
             raise ValueError(f"Invalid Role_ID: {Role_ID!r}")
        role=self.repo.read(Role_ID)
        if role is None:
            raise LookupError(f"Role with id {Role_ID} not found")
        return role

    def read_role_by_name(self, Name:str)->Optional[List[Role]]:
        if self._valid_name(Name) is None:
             raise ValueError(f"Invalid name: {Name!r}")
        role=self.repo.read_by_name(Name)
        if role is None :
            raise LookupError(f"Role with name {Name} not found")
        return role

    def list_role(self)->Role:
        return self.repo.list_all()