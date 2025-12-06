from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.models import AssignmentSubmission
from datetime import datetime
from typing import Optional, List


class AssignmentSubmissionRepo(BaseRepository):
    def __init__(self, session: Session):
        super().__init__(session, AssignmentSubmission)

    def create(self, Assignment_ID: int, Student_ID: int, SubmittedTime: datetime, GradePercentage: float) -> int:
        new_assignmentsub = AssignmentSubmission(
            Assignment_ID=Assignment_ID,
            Student_ID=Student_ID,
            SubmittedTime=SubmittedTime,
            GradePercentage=GradePercentage)
        self.add(new_assignmentsub)
        self.session.refresh(new_assignmentsub)
        return new_assignmentsub.AssignmentSubmission_ID

    def read(self, AssignmentSubmission_ID: int) -> Optional[AssignmentSubmission]:
        return self.get_by_id(AssignmentSubmission_ID)

    def read_by_assignment(self, Assignment_ID: int) -> List[AssignmentSubmission]:
        return (self.session.query(AssignmentSubmission).filter(AssignmentSubmission.Assignment_ID == Assignment_ID).all())

    def read_by_student(self, Student_ID: int) -> List[AssignmentSubmission]:
        return (self.session.query(AssignmentSubmission).filter(AssignmentSubmission.Student_ID == Student_ID).all())

    def read_before_submittedtime(self, SubmittedTime: datetime) -> List[AssignmentSubmission]:
        return (self.session.query(AssignmentSubmission).filter(AssignmentSubmission.SubmittedTime <= SubmittedTime).all())

    def read_after_submittedtime(self, SubmittedTime: datetime) -> List[AssignmentSubmission]:
        return (self.session.query(AssignmentSubmission).filter(AssignmentSubmission.SubmittedTime >= SubmittedTime).all())

    def read_by_grade(self, GradePercentage: float) -> List[AssignmentSubmission]:
        return (self.session.query(AssignmentSubmission).filter(AssignmentSubmission.GradePercentage == GradePercentage).all())

    def read_lower_grade(self, GradePercentage: float) -> List[AssignmentSubmission]:
        return (self.session.query(AssignmentSubmission).filter(AssignmentSubmission.GradePercentage <= GradePercentage).all())

    def read_higher_grade(self, GradePercentage: float) -> List[AssignmentSubmission]:
        return (self.session.query(AssignmentSubmission).filter(AssignmentSubmission.GradePercentage >= GradePercentage).all())

    def list_all(self) -> List[AssignmentSubmission]:
        return self.get_all()

    def update(self, AssignmentSubmission_ID: int, Assignment_ID: int, Student_ID: int, SubmittedTime: datetime, GradePercentage: float) -> Optional[int]:
        assignmentsub = self.get_by_id(AssignmentSubmission_ID)
        if assignmentsub is None:
            return None
        assignmentsub.Assignment_ID = Assignment_ID
        assignmentsub.Student_ID = Student_ID
        assignmentsub.SubmittedTime = SubmittedTime
        assignmentsub.GradePercentage = GradePercentage
        super().update(assignmentsub)
        self.session.refresh(assignmentsub)
        return assignmentsub.AssignmentSubmission_ID

    def delete(self, AssignmentSubmission_ID: int) -> bool:
        assignmentsub = self.get_by_id(AssignmentSubmission_ID)
        if assignmentsub is None:
            return False
        super().delete(assignmentsub)
        return True

    def read_by_student_and_assignments(self, Student_ID: int, Assignment_IDs: List[int]) -> List[AssignmentSubmission]:
        return self.session.query(AssignmentSubmission).filter(
            AssignmentSubmission.Student_ID == Student_ID,
            AssignmentSubmission.Assignment_ID.in_(Assignment_IDs)
        ).all()

    def read_by_student_before_date(self, Student_ID: int, SubmittedTime: datetime) -> List[AssignmentSubmission]:
        return self.session.query(AssignmentSubmission).filter(
            AssignmentSubmission.Student_ID == Student_ID,
            AssignmentSubmission.SubmittedTime <= SubmittedTime
        ).all()

    def delete_assignment(self, Assignment_ID: int) -> int:
        assignmentsub = self.session.query(AssignmentSubmission).filter(
            AssignmentSubmission.Assignment_ID == Assignment_ID).all()
        if assignmentsub == []:
            return 0
        for assignment in assignmentsub:
            self.session.delete(assignment)
        self.session.commit()
        return len(assignmentsub)

    def get_all_students_grades_with_score_below(self, score = 50) -> List: 
        stmt = (
            select(
            AssignmentSubmission.Student_ID,
            AssignmentSubmission.Assignment_ID,
            AssignmentSubmission.SubmittedTime,
            AssignmentSubmission.GradePercentage
            ).where(AssignmentSubmission.GradePercentage < score)
        )
        results = self.session.execute(stmt).all()
        return results