from app.repositories.assignmentsubmission_repo import AssignmentSubmissionRepo
from app.repositories.students_repo import StudentsRepo
from app.repositories.studentcourse_repo import StudentCourseRepo
from app.repositories.survey_repo import SurveyRepo
from app.repositories.attendance_repo import AttendanceRepo
from app.models.models import StudentCourse
from sqlalchemy.orm import Session


class AlertListService:

    def __init__(self, session: Session):
        self.session = session
        self.students_repo = StudentsRepo(session)
        self.survey_repo = SurveyRepo(session)
        self.studentcourse_repo = StudentCourseRepo(session)
        self.attendance_repo = AttendanceRepo(session)

        self.AllStudentCourses = []
        self.Alertlist = []

        self.get_all_studentcourses()

    def get_alert_list(self):
        # Example logic to get alert list based on students and surveys
        self.add_students_in_high_stresslevel_and_low_sleep_to_alertlist()
        self.add_students_in_low_attendance()
        self.add_students_in_low_grade()
        return self.Alertlist

    def get_all_studentcourses(self):
        self.AllStudentCourses = self.studentcourse_repo.get_all()
        return self.AllStudentCourses

    def add_students_in_high_stresslevel_and_low_sleep_to_alertlist(self):
        for student in self.AllStudentCourses:
            # Find recent 3 weeks survey data for each student
            recent_surveys = self.survey_repo.get_survey_info_within_a_few_weeks(student.Student_ID, weeks=3)
            Average_Sleep_Hours_Count = []
            Stess_Level_Flag = False
            Average_Sleep_Hours_Flag = False
            for i in range(len(recent_surveys)):
                survey = recent_surveys[i]
                # Support multiple possible attribute names coming from different repo implementations/tests
                stress_val = getattr(survey, 'StressLevel', None)
                if stress_val is None:
                    stress_val = getattr(survey, 'Stress_Level', None)
                if i == 0 and stress_val is not None and stress_val >= 4:
                    Stess_Level_Flag = True

                sleep_val = getattr(survey, 'AvgSleepHours', None)
                if sleep_val is None:
                    sleep_val = getattr(survey, 'Average_Sleep_Hours', None)
                if sleep_val is not None and sleep_val < 6:
                    Average_Sleep_Hours_Count.append(sleep_val)
            
            if len(Average_Sleep_Hours_Count) >= 3:
                if Average_Sleep_Hours_Count[-1] < 6 and Average_Sleep_Hours_Count[-2] < 6:
                    if Average_Sleep_Hours_Count[0] <= 4:
                        Average_Sleep_Hours_Flag = True

            if Stess_Level_Flag or Average_Sleep_Hours_Flag:
                student_info = self.students_repo.get_student_full_name_and_coursename_by_id(student.Student_ID)
                # determine stress level value for reporting (support different attribute names)
                latest = recent_surveys[0] if recent_surveys else None
                latest_stress = None
                if latest is not None:
                    latest_stress = getattr(latest, 'StressLevel', None) or getattr(latest, 'Stress_Level', None)

                self.Alertlist.append({
                    "Student_ID": student.Student_ID,
                    "First_Name": student_info.First_Name,
                    "Last_Name": student_info.Last_Name,
                    "Course_Name": student_info.Course_Name,
                    "Stress_Flag": Stess_Level_Flag,
                    "Sleep_Flag": Average_Sleep_Hours_Flag,
                    "Stress_Level": latest_stress
                })

    def add_students_in_low_attendance(self):
        # get all students' attendance data
        AllAttendanceData = self.attendance_repo.compute_student_total_sessions()
        for attendance in AllAttendanceData:
            # Module_ID = attendance.Module_ID
            Student_ID = attendance.Student_ID
            Attended_Count = attendance.TotalAttended
            Total_Sessions = attendance.TotalSessions

            Attendance_Rate = Attended_Count / Total_Sessions
            if Attendance_Rate < 0.75:
                existing_alert = next((a for a in self.Alertlist if a["Student_ID"] == Student_ID), None)

                if existing_alert:
                    existing_alert["Attendance_Rate"] = Attendance_Rate

                else: 
                    # get student info
                    student_info = self.students_repo.get_student_full_name_and_coursename_by_id(Student_ID)
                    self.Alertlist.append({
                        "Student_ID": Student_ID,
                        "First_Name": student_info.First_Name,
                        "Last_Name": student_info.Last_Name,
                        "Course_Name": student_info.Course_Name,
                        "Attendance_Rate": Attendance_Rate
                    })

    def add_students_in_low_grade(self):
        # get all students' assignment submission data
        assignment_repo = AssignmentSubmissionRepo(self.session)
        AllLowGradeData = assignment_repo.get_all_students_grades_with_score_below(50)
        for record in AllLowGradeData:
            if record.GradePercentage < 50:
                existing_alert = next((a for a in self.Alertlist if a["Student_ID"] == record.Student_ID), None)

                if existing_alert:
                    existing_alert["GradePercentage"] = record.GradePercentage

                else: 
                    student_info = self.students_repo.get_student_full_name_and_coursename_by_id(record.Student_ID)
                    self.Alertlist.append({
                        "Student_ID": record.Student_ID,
                        "First_Name": student_info.First_Name,
                        "Last_Name": student_info.Last_Name,
                        "Course_Name": student_info.Course_Name,
                        "GradePercentage": record.GradePercentage
                    })

    def generate_alert_report(self):
        # Generate a report based on the Alertlist
        report = []
        for alert in self.Alertlist:
            report_entry = f""
            if 'Stress_Flag' in alert and alert['Stress_Flag']:
                report_entry += f"High Stress Level: {alert.get('Stress_Level')}\n"
            if 'Sleep_Flag' in alert and alert['Sleep_Flag']:
                report_entry += "Low Average Sleep Hours\n"
            if 'Attendance_Rate' in alert:
                report_entry += f"Low Attendance Rate: {alert['Attendance_Rate']:.2%}\n"
            if 'GradePercentage' in alert:
                report_entry += f"Low Grade Percentage: {alert['GradePercentage']:.2f}%\n"
            report.append(report_entry)
        return report