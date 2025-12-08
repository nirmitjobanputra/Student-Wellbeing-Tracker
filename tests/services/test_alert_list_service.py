import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models.models import Base, StudentCourse, Module, Attendance
from app.services.alert_list_service import AlertListService
from types import SimpleNamespace


# ---------- Fixture for SQLAlchemy Test Session ----------
@pytest.fixture
def test_session():
    engine = create_engine("sqlite:///:memory:", echo=False)
    TestingSessionLocal = sessionmaker(bind=engine)

    Base.metadata.create_all(engine)
    session = TestingSessionLocal()
    yield session
    session.close()


# ---------- Helper Mock Classes ----------
class MockStudentsRepo:
    """Always returns a fake student name + course name."""
    def get_student_full_name_and_coursename_by_id(self, student_id):
        return SimpleNamespace(
            First_Name=f"FN{student_id}",
            Last_Name=f"LN{student_id}",
            Course_Name=f"Course{student_id}"
        )


class MockSurveyRepo:
    """Return survey objects for stress/sleep testing."""
    def __init__(self, survey_map):
        self.survey_map = survey_map  # dict: student_id -> list of survey objects

    def get_survey_info_within_a_few_weeks(self, student_id, weeks):
        return self.survey_map.get(student_id, [])


class MockStudentCourseRepo:
    """Return fixed StudentCourse records."""
    def __init__(self, student_ids):
        self.student_ids = student_ids

    def get_all(self):
        return [SimpleNamespace(Student_ID=sid) for sid in self.student_ids]


class MockAttendanceRepo:
    """Return attendance summary for low attendance testing."""
    def __init__(self, rows):
        self.rows = rows  # list of SimpleNamespace(Student_ID, TotalAttended, TotalSessions)

    def compute_student_total_sessions(self):
        return self.rows

    # Some service implementations call a different repo method name;
    # provide a compatibility alias so tests work with either version.
    def get_all_attendance_data_join_module(self):
        return self.rows


class MockAssignmentRepo:
    """Return assignment results for low grade testing."""
    def __init__(self, rows):
        self.rows = rows

    def get_all_students_grades_with_score_below(self, score):
        return self.rows


# ---------- Main Test ----------
def test_alert_list_service(test_session, monkeypatch):
    """
    Full test covering:
    - Stress-level alert
    - Sleep alert
    - Attendance alert
    - Low-grade alert
    """

    # ----- Mock Data -----
    # Student list
    student_ids = [1, 2, 3]

    # Survey data for stress + sleep logic
    survey_map = {
        1: [
            # latest survey first: make latest stress high and latest sleep low
            SimpleNamespace(StressLevel=5, AvgSleepHours=4),
            SimpleNamespace(StressLevel=3, AvgSleepHours=5),
            SimpleNamespace(StressLevel=2, AvgSleepHours=5),
        ],
        2: [
            SimpleNamespace(StressLevel=2, AvgSleepHours=7),
            SimpleNamespace(StressLevel=2, AvgSleepHours=7),
            SimpleNamespace(StressLevel=2, AvgSleepHours=7),
        ],
        3: []
    }

    # Attendance data
    attendance_rows = [
        SimpleNamespace(Student_ID=1, TotalAttended=3, TotalSessions=10),  # low attendance
        SimpleNamespace(Student_ID=2, TotalAttended=8, TotalSessions=10),  # good attendance
        SimpleNamespace(Student_ID=3, TotalAttended=2, TotalSessions=8),   # low attendance
    ]

    # Assignment grade data
    low_grade_rows = [
        SimpleNamespace(Student_ID=3, GradePercentage=40)
    ]

    # ----- Patch repos -----
    monkeypatch.setattr("app.services.alert_list_service.StudentsRepo", lambda s: MockStudentsRepo())
    monkeypatch.setattr("app.services.alert_list_service.SurveyRepo", lambda s: MockSurveyRepo(survey_map))
    monkeypatch.setattr("app.services.alert_list_service.StudentCourseRepo", lambda s: MockStudentCourseRepo(student_ids))
    monkeypatch.setattr("app.services.alert_list_service.AttendanceRepo", lambda s: MockAttendanceRepo(attendance_rows))
    monkeypatch.setattr("app.services.alert_list_service.AssignmentSubmissionRepo", lambda s: MockAssignmentRepo(low_grade_rows))

    # ----- Create service -----
    service = AlertListService(test_session)

    # ----- Act -----
    alerts = service.get_alert_list()

    # ----- Assert -----
    assert len(alerts) > 0

    # Convert to dict for quick lookup
    by_id = {a["Student_ID"]: a for a in alerts}

    # Student 1 should have:
    # - High stress
    # - Low sleep
    # - Low attendance
    assert 1 in by_id
    assert by_id[1]["Stress_Flag"] is True
    assert by_id[1]["Sleep_Flag"] is True
    assert "Attendance_Rate" in by_id[1]

    # Student 2:
    # - No stress or sleep issues
    # - Good attendance
    assert 2 not in [a["Student_ID"] for a in alerts] or "Attendance_Rate" not in (by_id.get(2) or {})

    # Student 3:
    # - No stress or sleep data
    # - Low attendance
    # - Low grade (40)
    assert 3 in by_id
    assert by_id[3]["Attendance_Rate"] < 0.75
    assert by_id[3]["GradePercentage"] == 40
