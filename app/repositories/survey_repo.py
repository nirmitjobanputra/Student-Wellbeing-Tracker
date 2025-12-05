from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import desc, select
from app.models.models import Survey
from typing import List, Optional

class SurveyRepo(BaseRepository):

    def __init__(self, session: Session):
        super().__init__(session, Survey)

    def get_survey_info_within_a_few_weeks(self, student_id, weeks=3) -> List:
        stmt = select(Survey).where(Survey.Student_ID == student_id).order_by(desc(Survey.Date)).limit(weeks)
        result = self.session.execute(stmt).scalars().all()
        return result
        
    #Create the survey   
    def create(self, Student_ID:int, StressLevel:int, AvgSleepHours:int)->Optional[int]:
        new_survey=Survey(
            Student_ID=Student_ID,
            StressLevel=StressLevel,
            AvgSleepHours=AvgSleepHours
        )
        self.add(new_survey)
        self.session.refresh(new_survey)
        return new_survey.Survey_ID
        
    
    #Read the survey by given survey ID
    def read(self, Survey_ID:int)->Optional[Survey]:
        return self.get_by_id(Survey_ID)
    
    
    #Read the survey by given student ID
    def read_with_student_ID(self, Student_ID:int)->Optional[list]:
        return (self.session.query(Survey).filter(Survey.Student_ID==Student_ID).all())
    
    
    #Read all the survey
    def list_all(self)->Optional[list]:
        return self.get_all()
    
    #Update Survey
    def update(self, Survey_ID:int, StressLevel:int, AvgSleepHours:int)->Optional[int]:
        survey=self.get_by_id(Survey_ID)
        if survey is None:
            return None
        survey.StressLevel=StressLevel
        survey.AvgSleepHours=AvgSleepHours
        super().update(survey)
        return survey.Survey_ID
    
    #Delete Survey
    def delete(self, Survey_ID:int)->Optional[bool]:
        survey=self.get_by_id(Survey_ID)
        if survey is None:
            return False
        super().delete(survey)
        return True
