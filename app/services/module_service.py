from sqlalchemy.orm import Session
from typing import Optional,List
from app.repositories.module_repo import ModuleRepo
from app.models.models import Module

class ModuleService:
    def __init__(self, session: Session):
        self.repo = ModuleRepo(session)

    def _valid_moduleID(self, value:int)->Optional[int]:
        if isinstance(value, int):
            if value >0:
                return value
            else:
                return None
        return None

    def _valid_courseID(self, value:int)->Optional[int]:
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

    def _valid_week(self, value:int)->Optional[int]:
        if isinstance(value, int):
            if value >0:
                return value
            else:
                return None
        return None

    def _valid_sessions(self, value:int)->Optional[int]:
        if isinstance(value, int):
            if value >0:
                return value
            else:
                return None
        return None

    def read_module(self, Module_ID:int)->Optional[List[Module]]:
        if self._valid_moduleID(Module_ID) is None:
             raise ValueError(f"Invalid Module_ID: {Module_ID!r}")
        module=self.repo.read(Module_ID)
        if module is None:
            raise LookupError(f"Module with id {Module_ID} not found")
        return module

    def read_module_by_name(self, Name:str)->Optional[List[Module]]:
        if self._valid_name(Name) is None:
             raise ValueError(f"Invalid name: {Name!r}")
        module=self.repo.read_by_name(Name)
        if module is None :
            raise LookupError(f"Module with name {Name} not found")
        return module

    def read_module_by_course(self, Course_ID:int)->Optional[List[Module]]:
        if self._valid_courseID(Course_ID) is None:
             raise ValueError(f"Invalid Course_ID: {Course_ID!r}")
        module=self.repo.read_by_course(Course_ID)
        if not module :
            raise LookupError(f"Module with Course_ID {Course_ID} not found")
        return module

    def read_module_by_week(self, Weeks:int)->Optional[List[Module]]:
        if self._valid_week(Weeks) is None:
             raise ValueError(f"Invalid Weeks: {Weeks!r}")
        module=self.repo.read_by_week(Weeks)
        if not module:
            raise LookupError(f"Module with Weeks {Weeks} not found")
        return module

    def read_module_by_sessions(self, SessionsPerWeek:int)->Optional[List[Module]]:
        if self._valid_sessions(SessionsPerWeek) is None:
             raise ValueError(f"Invalid SessionsPerWeek: {SessionsPerWeek!r}")
        module=self.repo.read_by_sessions(SessionsPerWeek)
        if not module:
            raise LookupError(f"Module with SessionsPerWeek {SessionsPerWeek} not found")
        return module

    def list_module(self)->Module:
        return self.repo.list_all()