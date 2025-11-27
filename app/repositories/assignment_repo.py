from base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select
from models.models import Assignment

class AssignmentRepo(BaseRepository):
    def __init__(self, session: Session):
        super().__init__(session)

    def add(self, assignment: Assignment) -> Assignment:
        self.session.add(assignment)
        self.session.commit()
        self.session.refresh(assignment)
        return assignment
        
