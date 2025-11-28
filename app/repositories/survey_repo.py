from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.models import Survey
from typing import List, Optional

#++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
# Catch the user's role will be finished after the streamlit finished.+++
#                                                                     +++
#++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++


class SurveyRepo(BaseRepository):
    def __init__(self, session: Session):
        super().__init__(session, Survey)
#=====================================================================================================================================
#Announce the authorization of roles first.
CRUD_Allowed_Role=['Admin']
Read_Only_Role=['Wellbeing Officer']
#Remove the '#' below if you want to authorize CURD to wellbeing officer
#CRUD_Allowed_Role=['Admin','Wellbeing Officer']
#=====================================================================================================================================
#Verify function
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
#=======================================================================================================================================
#Create the survey   
def create_survey(session, Role:str, Student_ID:int, StressLevel:int, AvgSleepHours:int)->Optional[int]:
    if _CUD_allowed(Role) is False:
        return None
    if _valid_Stress(StressLevel) is False:
        return None
    if _valid_Sleep(AvgSleepHours) is False:
        return None
    
    new_survey=Survey(
        Student_ID=Student_ID,
        StressLevel=StressLevel,
        AvgSleepHours=AvgSleepHours
    )
    session.add(new_survey)
    session.commit()
    session.refresh(new_survey)
    return new_survey.Survey_ID
    
#=======================================================================================================================================
#Read the survey by given survey ID
def read_survey(session, Role:str, Survey_ID:int)->Optional[str]:
    if _read_allowed(Role) is False:
        return None
    return(session.query(Survey).filter(Survey.Survey_ID==Survey_ID).first())

#=======================================================================================================================================
#Read the survey by given student ID
def read_survey_with_student_ID(session, Role:str, Student_ID:int)->Optional[str]:
    if _read_allowed(Role) is False:
        return None
    return(session.query(Survey).filter(Survey.Student_ID==Student_ID).all())

#=======================================================================================================================================
#Read all the survey
def list_survey(session, Role:str)->Optional[str]:
    if _read_allowed(Role) is False:
        return None
    return (session.query(Survey).all())
#=======================================================================================================================================
#Update Survey
def update_survey(session, Role:str, Survey_ID:int, StressLevel:int, AvgSleepHours:int)->Optional[int]:
    if _CUD_allowed(Role) is False:
        return None
    if _valid_Stress(StressLevel) is False:
        return None
    if _valid_Sleep(AvgSleepHours) is False:
        return None
    survey=read_survey(session, Role, Survey_ID)
    if survey is None:
        return None

    survey.StressLevel=StressLevel
    survey.AvgSleepHours=AvgSleepHours
    session.commit()
    session.refresh(survey)
    return survey.Survey_ID
#=======================================================================================================================================
#Delete Survey
def delete_survey(session, Role:str, Survey_ID:int)->Optional[bool]:
    if _CUD_allowed(Role) is False:
        return False
    survey=read_survey(session, Role, Survey_ID)
    if survey is None:
        return False
    session.delete(survey)
    session.commit()
    return True
