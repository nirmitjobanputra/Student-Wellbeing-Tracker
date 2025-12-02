from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select
from datetime import datetime
from app.models.models import Assignment
from typing import List, Optional

class AssignmentRepo(BaseRepository):
    def __init__(self, session: Session):
        super().__init__(session, Assignment)
        
    #First Create
    def create(self, Module_ID:int, Name:str, Deadline:datetime)->int:
        new_assignment=Assignment(
            Module_ID=Module_ID,
            Name=Name,
            Deadline=Deadline)
        self.add(new_assignment)
        self.session.refresh(new_assignment)
        return new_assignment.Assignment_ID
        
    #Sereval possible reading ways
    def read(self, Assignment_ID:int)->Optional[Assignment]:
        return self.get_by_id(Assignment_ID)
        
    def read_by_module(self, Module_ID:int)->List[Assignment]:
        return (self.session.query(Assignment).filter(Assignment.Module_ID==Module_ID).all())
        
    def read_on_deadline(self, Deadline:datetime)->List[Assignment]:
        return (self.session.query(Assignment).filter(Assignment.Deadline==Deadline).all()) #Read assignment on inputed deadline
        
    def read_before_deadline(self, Deadline:datetime)->List[Assignment]:
        return (self.session.query(Assignment).filter(Assignment.Deadline < Deadline).all()) #Read assignment before inputed deadline
        
    def read_after_deadline(self, Deadline:datetime)->List[Assignment]:
        return (self.session.query(Assignment).filter(Assignment.Deadline > Deadline).all()) #Read assignment after inputed deadline
        
    def list_all(self)->List[Assignment]:
        return self.get_all()
        
    #Then update
    def update(self,Assignment_ID:int, Module_ID:int, Name:str, Deadline:datetime)->Optional[int]:
        assignment=self.get_by_id(Assignment_ID)
        if assignment is None: #return None if the Assignment_ID is valid but not exist
            return None
        assignment.Module_ID=Module_ID
        assignment.Name=Name
        assignment.Deadline=Deadline
        super().update(assignment)
        self.session.refresh(assignment)
        return assignment.Assignment_ID
        
    #Then delete, maybe by assignment_id, or module_id to do a multiple-deleting
    def delete(self, Assignment_ID:int)->bool:
        assignment=self.get_by_id(Assignment_ID)
        if assignment is None:
            return False
        super().delete(assignment)
        return True
        
    def delete_by_module(self, Module_ID:int)->int:
        assignment_module=self.session.query(Assignment).filter(Assignment.Module_ID==Module_ID).all()
        if assignment_module==[]:
            return 0
        for assignment in assignment_module:
            super().delete(assignment)
        return len(assignment_module)