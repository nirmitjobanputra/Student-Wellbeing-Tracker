# tests/test_alert_list.py
from types import SimpleNamespace
from sqlalchemy.orm import sessionmaker
import datetime
import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
import sys
import os
import bcrypt

# Add parent directory to path to import seed_db
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(root_dir)
# Add app directory to path to import models (avoiding app.py conflict)
sys.path.append(os.path.join(root_dir, 'app'))

from app.services.alert_list import AlertListService

# Helper fakes
class FakeStudentsRepo:
    def __init__(self, _): pass
    def get_student_full_name_and_coursename_by_id(self, student_id):
        return SimpleNamespace(First_Name=f"F{student_id}", Last_Name=f"L{student_id}", Course_Name=f"C{student_id}")

class FakeSurveyRepoHighStress:
    def __init__(self, _): pass
    def get_survey_info_within_a_few_weeks(self, student_id, weeks=3):
        # recent surveys: index 0 is latest
        return [
            SimpleNamespace(StressLevel=4, Average_Sleep_Hours=5),
            SimpleNamespace(StressLevel=3, Average_Sleep_Hours=5),
            SimpleNamespace(StressLevel=2, Average_Sleep_Hours=4),
        ]

class FakeSurveyRepoNoStress:
    def __init__(self, _): pass
    def get_survey_info_within_a_few_weeks(self, student_id, weeks=3):
        return [
            SimpleNamespace(StressLevel=1, Average_Sleep_Hours=8),
            SimpleNamespace(StressLevel=1, Average_Sleep_Hours=7),
        ]

class FakeStudentCourseRepo:
    def __init__(self, _): pass
    def get_all(self):
        # simulate two student-course rows
        return [SimpleNamespace(Student_ID=1), SimpleNamespace(Student_ID=2)]

class FakeAttendanceRepoLow:
    def __init__(self, _): pass
    def get_all_attendance_data_join_module(self):
        # attendance record with low attendance (2 attended of (4 weeks * 1 session/week) = 0.5)
        return [SimpleNamespace(Module_ID=10, Student_ID=99, SessionsCount=2, MaxWeek=4, SessionsPerWeek=1)]

def make_service_with_fakes(survey_repo=None, attendance_repo=None, studentcourse_repo=None):
    svc = AlertListService.__new__(AlertListService)  # bypass __init__
    # provide a minimal session shim so repos that call `session.execute(...).all()` don't fail
    svc.session = SimpleNamespace(execute=lambda stmt: SimpleNamespace(all=lambda: []))
    svc.students_repo = FakeStudentsRepo(None)
    svc.survey_repo = survey_repo or FakeSurveyRepoNoStress(None)
    svc.studentcourse_repo = studentcourse_repo or FakeStudentCourseRepo(None)
    svc.attendance_repo = attendance_repo or FakeAttendanceRepoLow(None)
    svc.Alertlist = []
    svc.AllStudentCourses = svc.studentcourse_repo.get_all()
    return svc

def test_high_stress_and_low_sleep_added_to_alertlist():
    svc = make_service_with_fakes(survey_repo=FakeSurveyRepoHighStress(None))
    svc.get_alert_list()
    # Should have alerts for student 1 (from AllStudentCourses) due to high stress/sleep flags
    assert any(a["Student_ID"] == 1 for a in svc.Alertlist)

def test_low_attendance_added_to_alertlist():
    svc = make_service_with_fakes(attendance_repo=FakeAttendanceRepoLow(None))
    # call only attendance-specific method to isolate
    svc.add_students_in_low_attendance()
    assert any(a["Student_ID"] == 99 for a in svc.Alertlist)

def test_generate_alert_report_contains_expected_text():
    svc = make_service_with_fakes(survey_repo=FakeSurveyRepoHighStress(None))
    svc.get_alert_list()
    reports = svc.generate_alert_report()
    assert any("High Stress Level" in r or "Low Average Sleep" in r for r in reports)