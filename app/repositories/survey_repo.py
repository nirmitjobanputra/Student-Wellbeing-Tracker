from repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import desc, select
from app.models.models import Survey


class SurveyRepo(BaseRepository):

    def __init__(self, session: Session):
        super().__init__(session, Survey)

    def get_all_survey_info_by_student_id(self, student_id: int):
        stmt = select(Survey).where(Survey.Student_ID == student_id).order_by(desc(Survey.Date)).limit(3)
        result = self.session.execute(stmt).scalars().all()
        return result
