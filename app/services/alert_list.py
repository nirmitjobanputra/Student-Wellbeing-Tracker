from repositories.students_repo import StudentsRepo
from repositories.survey_repo import SurveyRepo
from sqlalchemy.orm import Session


class AlertListService:

    __alert_list__ = None

    def get_alert_list(self):
        if self.__alert_list__ is None:
            survey = SurveyRepo(Session())
            survey_res = survey.get_survey_info_within_latest_3_weeks()
    
    def search_for_students_may_have_issues(self): 
        #if 