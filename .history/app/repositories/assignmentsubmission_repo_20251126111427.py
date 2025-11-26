from sqlalchemy.orm import Session
from sqlalchemy import select
from models.models import AssignmentSubmission

class AssignmentSubmissionRepo:
    def __init__(self, session: Session):
        self.session = session


    