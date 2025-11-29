from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.models import AssignmentSubmission


class AssignmentSubmissionRepo(BaseRepository):
    def __init__(self, session: Session):
        super().__init__(session, AssignmentSubmission)


    def get_all_students_grade_under_50(self): 
        stmt = (
            select(
            AssignmentSubmission.Student_ID,
            AssignmentSubmission.Assignment_ID,
            AssignmentSubmission.SubmittedTime,
            AssignmentSubmission.GradePercentage
            ).where(AssignmentSubmission.GradePercentage < 50)
        )
        results = self.session.execute(stmt).all()
        return results