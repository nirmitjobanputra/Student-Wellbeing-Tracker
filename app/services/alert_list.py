from repositories.students_repo import StudentsRepo
from repositories.studentcourse_repo import StudentCourseRepo
from repositories.survey_repo import SurveyRepo
from app.models.models import StudentCourse
from sqlalchemy.orm import Session


class AlertListService:

    def __init__(self, session: Session):
        self.session = session
        self.students_repo = StudentsRepo(session)
        self.survey_repo = SurveyRepo(session)
        self.studentcourse_repo = StudentCourseRepo(session)

    def get_alert_list(self):
        # Example logic to get alert list based on students and surveys
        AllStudents = self.studentcourse_repo.get_all()
        alert_list = []
        for student in AllStudents:
            recent_surveys = self.survey_repo.get_survey_info_within_latest_3_weeks(student.Student_ID)
            Stess_Level_Flag = False
            Average_Sleep_Hours_Flag = False
            SH_less_than_6_count = 0
            SH_less_than
            for survey in recent_surveys:
                if survey.Stress_Level >= 4:
                    Stess_Level_Flag = True
                
                
                ''''if survey.Needs_Attention:
                    student_info = self.students_repo.get_student_full_name_and_coursename_by_id(student.Student_ID)
                    alert_list.append({
                        "Student_ID": student.Student_ID,
                        "First_Name": student_info.First_Name,
                        "Last_Name": student_info.Last_Name,
                        "Course_Name": student_info.Course_Name,
                        "Stress_Level": survey.Stress_Level
                        "Average_Sleep_Hours": survey.Average_Sleep_Hours
                    })''''
        

        