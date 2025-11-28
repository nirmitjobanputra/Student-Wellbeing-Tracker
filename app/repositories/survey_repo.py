from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.models import Survey
from typing import List, Optional

#++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
# Catch the user's role will be finished after the streamlit finished.+++
#                                                                     +++
#++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
#=====================================================================================================================================
#Announce the authorization of roles first.
CRUD_Allowed_Role=['Admin']
Read_Only_Role=['Wellbeing Officer']
#Remove the '#' below if you want to authorize CURD to wellbeing officer
#CRUD_Allowed_Role=['Admin','Wellbeing Officer']

class SurveyRepo(BaseRepository):
    def __init__(self, session: Session):
        super().__init__(session, Survey)

    #=====================================================================================================================================
    #Verify function
    def _valid_Stress(self, StressLevel:int)->bool:
        if 1<=StressLevel<=5:
            return True
        else:
            return False
    def _valid_Sleep(self, AvgSleepHours:int)->bool:
        if 1<=AvgSleepHours<=24:
            return True
        else:
            return False
    def _read_allowed(self, Role:str)->bool:
        return Role in CRUD_Allowed_Role or Role in Read_Only_Role
    def _CUD_allowed(self, Role:str)->bool:
         return Role in CRUD_Allowed_Role 
    #=======================================================================================================================================
    #Create the survey   
    def create_survey_class(self, session, Role:str, Student_ID:int, StressLevel:int, AvgSleepHours:int)->Optional[int]:
        if self._CUD_allowed(Role) is False:
            return None
        if self._valid_Stress(StressLevel) is False:
            return None
        if self._valid_Sleep(AvgSleepHours) is False:
            return None
        
        new_survey=Survey(
            Student_ID=Student_ID,
            StressLevel=StressLevel,
            AvgSleepHours=AvgSleepHours
        )
        self.add(new_survey)
        session.refresh(new_survey)
        return new_survey.Survey_ID
        
    #=======================================================================================================================================
    #Read the survey by given survey ID
    def read_survey_class(self, session, Role:str, Survey_ID:int)->Optional[str]:
        if self._read_allowed(Role) is False:
            return None
        return self.get_by_id(Survey_ID)
    
    #=======================================================================================================================================
    #Read the survey by given student ID
    def read_survey_with_student_ID_class(self,session, Role:str, Student_ID:int)->Optional[str]:
        if self._read_allowed(Role) is False:
            return None
        return (session.query(Survey).filter(Survey.Student_ID==Student_ID).all())
    
    #=======================================================================================================================================
    #Read all the survey
    def list_survey_class(self,session, Role:str)->Optional[str]:
        if self._read_allowed(Role) is False:
            return None
        return self.get_all()
    #=======================================================================================================================================
    #Update Survey
    def update_survey_class(self,session, Role:str, Survey_ID:int, StressLevel:int, AvgSleepHours:int)->Optional[int]:
        if self._CUD_allowed(Role) is False:
            return None
        if self._valid_Stress(StressLevel) is False:
            return None
        if self._valid_Sleep(AvgSleepHours) is False:
            return None
        survey=self.read_survey_class(session, Role, Survey_ID)
        if survey is None:
            return None
    
        survey.StressLevel=StressLevel
        survey.AvgSleepHours=AvgSleepHours
        self.update(survey)
        return survey.Survey_ID
    #=======================================================================================================================================
    #Delete Survey
    def delete_survey_class(self,session, Role:str, Survey_ID:int)->Optional[bool]:
        if self._CUD_allowed(Role) is False:
            return False
        survey=self.read_survey_class(session, Role, Survey_ID)
        if survey is None:
            return False
        self.delete(survey)
        return True

#=====================================================================================================================================
#Below are interfaces to the test_CRUD_Survey, which call the function in SurveyRepo class.

def _valid_Stress(StressLevel:int)->bool:
    if 1<=StressLevel<=5:
        return True
    else:
        return False
def _valid_Sleep(AvgSleepHours:int)->bool:
    if 1<=AvgSleepHours<=24:
        return True
    else:
        return False
def _read_allowed(Role:str)->bool:
    return Role in CRUD_Allowed_Role or Role in Read_Only_Role
def _CUD_allowed(Role:str)->bool:
     return Role in CRUD_Allowed_Role 

def create_survey(session, Role:str, Student_ID:int, StressLevel:int, AvgSleepHours:int)->Optional[int]:
    repo=SurveyRepo(session)
    return repo.create_survey_class(session,Role,Student_ID,StressLevel,AvgSleepHours)
def read_survey(session, Role:str, Survey_ID:int)->Optional[str]:
    repo=SurveyRepo(session)
    return repo.read_survey_class(session, Role, Survey_ID)
def read_survey_with_student_ID(session, Role:str, Student_ID:int)->Optional[str]:
    repo=SurveyRepo(session)
    return repo.read_survey_with_student_ID_class(session, Role, Student_ID)
def list_survey(session, Role:str)->Optional[str]:
    repo=SurveyRepo(session)
    return repo.list_survey_class(session, Role)
def update_survey(session, Role:str, Survey_ID:int, StressLevel:int, AvgSleepHours:int)->Optional[int]:
    repo=SurveyRepo(session)
    return repo.update_survey_class(session, Role, Survey_ID, StressLevel, AvgSleepHours)
def delete_survey(session, Role:str, Survey_ID:int)->Optional[bool]:
    repo=SurveyRepo(session)
    return repo.delete_survey_class(session, Role, Survey_ID)
