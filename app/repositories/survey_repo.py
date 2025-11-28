from repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import desc, select
from app.models.models import Survey


class SurveyRepo(BaseRepository):

    def __init__(self, session: Session):
        super().__init__(session, Survey)

    def get_survey_info_within_latest_3_weeks(self):
        stmt = select(Survey).order_by(desc(Survey.Date)).limit(3)
        result = self.session.execute(stmt).scalars().all()
        return result
