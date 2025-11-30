from sqlalchemy.orm import Session
from typing import Optional, List
from app.repositories.survey_repo import SurveyRepo 
from app.models.models import Survey
# Catch the user's role will be finished after the streamlit finished.



#Announce the authorization of roles first.
CRUD_Allowed_Role=['Admin']
Read_Only_Role=['Wellbeing Officer']
#Remove the '#' below if you want to authorize CURD to wellbeing officer
#CRUD_Allowed_Role=['Admin','Wellbeing Officer']
class SurveyService:
    def __init__(self, session: Session):
        self.repo = SurveyRepo(session)
    #Verify authorization
    def _read_allowed(self, Role:str)->bool:
        return Role in CRUD_Allowed_Role or Role in Read_Only_Role
    def _CUD_allowed(self, Role:str)->bool:
         return Role in CRUD_Allowed_Role 
    
    #Verify function
    #Dislike name, input string, for int input, if leave empty will raise error.
    def _valid_Stress(self, StressLevel:int)->bool:
        if isinstance(StressLevel,int):
            if 1<=StressLevel<=5:
                return True
            else:
                return False
        else:
            return False
    def _valid_Sleep(self, AvgSleepHours:int)->bool:
        if isinstance(AvgSleepHours,int):
            if 1<=AvgSleepHours<=24:
                return True
            else:
                return False
        else:
            return False
    #Similarly add valid Student&survey ID here (no need for check name, survey has no such term)
    def _valid_studentID(self, value:int)->Optional[int]:
        if isinstance(value, int):
            if value >0:
                return value
            else:
                return None
        return None
    def _valid_surveyID(self, value:int)->Optional[int]:
        if isinstance(value, int):
            if value >0:
                return value
            else:
                return None
        return None
    def create_survey(self, Role:str, Student_ID:int, StressLevel:int, AvgSleepHours:int)->Optional[int]:
        if self._CUD_allowed(Role) is False:
            raise PermissionError(f"Role '{Role}' is not allowed to create surveys")
        if self._valid_Stress(StressLevel) is False:
            raise ValueError(f"Invalid StressLevel: {StressLevel!r} (must be 1-5)")
        if self._valid_Sleep(AvgSleepHours) is False:
            raise ValueError(f"Invalid AvgSleepHours: {AvgSleepHours!r} (must be 1-24)")
        if self._valid_studentID(Student_ID) is None:
            raise ValueError(f"Invalid Student_ID: {Student_ID!r}")
        return self.repo.create(Student_ID, StressLevel, AvgSleepHours)
        
    def read_survey(self,Role:str, Survey_ID:int)->Optional[Survey]:
        if self._read_allowed(Role) is False:
            raise PermissionError(f"Role '{Role}' is not allowed to read surveys")
        if self._valid_surveyID(Survey_ID) is None:
            raise ValueError(f"Invalid Survey_ID: {Survey_ID!r}")
        survey=self.repo.read(Survey_ID)
        if survey is None:
            raise LookupError(f"Survey with id {Survey_ID} not found")
        return survey
        
    def read_survey_with_student_ID(self, Role:str, Student_ID:int)->Optional[Survey]:
        if self._read_allowed(Role) is False:
            raise PermissionError(f"Role '{Role}' is not allowed to read surveys by student ID")
        if self._valid_studentID(Student_ID) is None:
            raise ValueError(f"Invalid Student_ID: {Student_ID!r}")
        return self.repo.read_with_student_ID(Student_ID) #Different with survey, maybe a student with id in Students table, but no survey id.
    
    def list_survey(self, Role:str)->Optional[Survey]:
        if self._read_allowed(Role) is False:
            raise PermissionError(f"Role '{Role}' is not allowed to list all surveys")
        return self.repo.list_all()
        
    def update_survey(self,Role:str, Survey_ID:int, StressLevel:int, AvgSleepHours:int)->Optional[int]:
        if self._CUD_allowed(Role) is False:
            raise PermissionError(f"Role '{Role}' is not allowed to update surveys")
        if self._valid_Stress(StressLevel) is False:
            raise ValueError(f"Invalid StressLevel: {StressLevel!r} (must be 1-5)")
        if self._valid_Sleep(AvgSleepHours) is False:
            raise ValueError(f"Invalid AvgSleepHours: {AvgSleepHours!r} (must be 1-24)")
        if self._valid_surveyID(Survey_ID) is None:
            raise ValueError(f"Invalid Survey_ID: {Survey_ID!r}")
        survey_up_id=self.repo.update(Survey_ID, StressLevel, AvgSleepHours)
        if survey_up_id is None:
            raise LookupError(f"Survey with id {Survey_ID} not found")
        return survey_up_id

    def delete_survey(self, Role:str, Survey_ID:int)->Optional[bool]:
        if self._CUD_allowed(Role) is False:
            raise PermissionError(f"Role '{Role}' is not allowed to delete surveys")
        if self._valid_surveyID(Survey_ID) is None:
            raise ValueError(f"Invalid Survey_ID: {Survey_ID!r}")
        survey_del=self.repo.delete(Survey_ID)
        if survey_del is False:
             raise LookupError(f"Survey with id {Survey_ID} not found")
        return True