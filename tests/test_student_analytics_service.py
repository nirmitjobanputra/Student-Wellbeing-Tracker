"""
Testing for Student Analytics Service - Business Logic Tests!!!!!!
Following TDD rules outlined by David: These tests are written FIRST and should FAIL initially.

Tests cover:
- Attendance percentage calculation
- Average grade calculation
- Total sessions calculation
- Attendance percentile binning
- Multi-course enrollment logic
"""

import pytest
from app.services.student_analytics_service import StudentAnalyticsService



# Attendance Calculation Tests


class TestAttendanceCalculation:
    """Test attendance percentage calculation business logic."""
    
    def test_calculate_attendance_percentage_normal_case(self):
        """Test attendance calculation with normal values."""
        # Given: A student attended 18 out of 20 sessions
        attended_sessions = 18
        total_sessions = 20
        
        # When: Calculating attendance percentage
        result = StudentAnalyticsService.calculate_attendance_percentage(
            attended_sessions, total_sessions
        )
        
        # Then: Should return 90.0%
        assert result == 90.0
    
    def test_calculate_attendance_percentage_zero_total_sessions(self):
        """Test attendance calculation when total sessions is zero (edge case)."""
        # Given: Zero total sessions (prevents division by zero)
        attended_sessions = 0
        total_sessions = 0
        
        # When: Calculating attendance percentage
        result = StudentAnalyticsService.calculate_attendance_percentage(
            attended_sessions, total_sessions
        )
        
        # Then: Should return 0.0 to avoid division by zero
        assert result == 0.0
    
    def test_calculate_attendance_percentage_perfect_attendance(self):
        """Test attendance calculation with 100% attendance."""
        # Given: Perfect attendance
        attended_sessions = 15
        total_sessions = 15
        
        # When: Calculating attendance percentage
        result = StudentAnalyticsService.calculate_attendance_percentage(
            attended_sessions, total_sessions
        )
        
        # Then: Should return 100.0%
        assert result == 100.0
    
    def test_calculate_attendance_percentage_no_attendance(self):
        """Test attendance calculation with 0% attendance."""
        # Given: No attendance
        attended_sessions = 0
        total_sessions = 15
        
        # When: Calculating attendance percentage
        result = StudentAnalyticsService.calculate_attendance_percentage(
            attended_sessions, total_sessions
        )
        
        # Then: Should return 0.0%
        assert result == 0.0
    
    def test_calculate_attendance_percentage_partial_session(self):
        """Test attendance calculation with decimal result."""
        # Given: 5 out of 6 sessions attended
        attended_sessions = 5
        total_sessions = 6
        
        # When: Calculating attendance percentage
        result = StudentAnalyticsService.calculate_attendance_percentage(
            attended_sessions, total_sessions
        )
        
        # Then: Should return 83.33...%
        assert result == pytest.approx(83.333, rel=0.01)


# Average Grade Calculation Tests


class TestAverageGradeCalculation:
    """Test average grade calculation business logic."""
    
    def test_calculate_average_grade_with_multiple_submissions(self):
        """Test average grade calculation with multiple submissions."""
        # Given: List of grade percentages
        grades = [85.0, 90.0, 78.5]
        
        # When: Calculating average grade
        result = StudentAnalyticsService.calculate_average_grade(grades)
        
        # Then: Should return average (84.5)
        assert result == pytest.approx(84.5, rel=0.01)
    
    def test_calculate_average_grade_with_no_submissions(self):
        """Test average grade calculation with no submissions."""
        # Given: Empty list of grades
        grades = []
        
        # When: Calculating average grade
        result = StudentAnalyticsService.calculate_average_grade(grades)
        
        # Then: Should return None
        assert result is None
    
    def test_calculate_average_grade_single_submission(self):
        """Test average grade calculation with single submission."""
        # Given: Single grade
        grades = [92.5]
        
        # When: Calculating average grade
        result = StudentAnalyticsService.calculate_average_grade(grades)
        
        # Then: Should return that grade
        assert result == 92.5
    
    def test_calculate_average_grade_with_perfect_scores(self):
        """Test average grade calculation with all 100% scores."""
        # Given: All perfect scores
        grades = [100.0, 100.0, 100.0]
        
        # When: Calculating average grade
        result = StudentAnalyticsService.calculate_average_grade(grades)
        
        # Then: Should return 100.0
        assert result == 100.0
    
    def test_calculate_average_grade_with_failing_grades(self):
        """Test average grade calculation with failing grades."""
        # Given: Failing grades
        grades = [45.0, 38.5, 52.0]
        
        # When: Calculating average grade
        result = StudentAnalyticsService.calculate_average_grade(grades)
        
        # Then: Should return average (45.166...)
        assert result == pytest.approx(45.166, rel=0.01)



# Total Sessions Calculation Tests


class TestTotalSessionsCalculation:
    """Test total sessions calculation for a course."""
    
    def test_calculate_total_sessions_normal_case(self):
        """Test total sessions calculation with normal values."""
        # Given: Course with 12 weeks and 3 sessions per week
        weeks = 12
        sessions_per_week = 3
        
        # When: Calculating total sessions
        result = StudentAnalyticsService.calculate_total_sessions(
            weeks, sessions_per_week
        )
        
        # Then: Should return 36
        assert result == 36
    
    def test_calculate_total_sessions_zero_weeks(self):
        """Test total sessions calculation with zero weeks."""
        # Given: Zero weeks (edge case)
        weeks = 0
        sessions_per_week = 3
        
        # When: Calculating total sessions
        result = StudentAnalyticsService.calculate_total_sessions(
            weeks, sessions_per_week
        )
        
        # Then: Should return 0
        assert result == 0
    
    def test_calculate_total_sessions_zero_sessions_per_week(self):
        """Test total sessions calculation with zero sessions per week."""
        # Given: Zero sessions per week (edge case)
        weeks = 12
        sessions_per_week = 0
        
        # When: Calculating total sessions
        result = StudentAnalyticsService.calculate_total_sessions(
            weeks, sessions_per_week
        )
        
        # Then: Should return 0
        assert result == 0
    
    def test_calculate_total_sessions_single_session_per_week(self):
        """Test total sessions calculation with one session per week."""
        # Given: One session per week for 10 weeks
        weeks = 10
        sessions_per_week = 1
        
        # When: Calculating total sessions
        result = StudentAnalyticsService.calculate_total_sessions(
            weeks, sessions_per_week
        )
        
        # Then: Should return 10
        assert result == 10


# Attendance Percentile Binning Tests

class TestAttendancePercentileBinning:
    """Test attendance percentile binning logic."""
    
    def test_get_attendance_percentile_bin_low_range(self):
        """Test percentile binning for low attendance (0-10%)."""
        # Given: Attendance of 5%
        attendance_pct = 5.0
        
        # When: Getting percentile bin
        result = StudentAnalyticsService.get_attendance_percentile_bin(
            attendance_pct
        )
        
        # Then: Should return "0-10%"
        assert result == "0-10%"
    
    def test_get_attendance_percentile_bin_mid_range(self):
        """Test percentile binning for mid attendance (50-60%)."""
        # Given: Attendance of 55%
        attendance_pct = 55.0
        
        # When: Getting percentile bin
        result = StudentAnalyticsService.get_attendance_percentile_bin(
            attendance_pct
        )
        
        # Then: Should return "50-60%"
        assert result == "50-60%"
    
    def test_get_attendance_percentile_bin_high_range(self):
        """Test percentile binning for high attendance (90-100%)."""
        # Given: Attendance of 95%
        attendance_pct = 95.0
        
        # When: Getting percentile bin
        result = StudentAnalyticsService.get_attendance_percentile_bin(
            attendance_pct
        )
        
        # Then: Should return "90-100%"
        assert result == "90-100%"
    
    def test_get_attendance_percentile_bin_exact_boundary_lower(self):
        """Test percentile binning at exact lower boundary."""
        # Given: Attendance of exactly 50%
        attendance_pct = 50.0
        
        # When: Getting percentile bin
        result = StudentAnalyticsService.get_attendance_percentile_bin(
            attendance_pct
        )
        
        # Then: Should return "50-60%"
        assert result == "50-60%"
    
    def test_get_attendance_percentile_bin_exact_boundary_upper(self):
        """Test percentile binning at exact upper boundary."""
        # Given: Attendance of exactly 100%
        attendance_pct = 100.0
        
        # When: Getting percentile bin
        result = StudentAnalyticsService.get_attendance_percentile_bin(
            attendance_pct
        )
        
        # Then: Should return "90-100%"
        assert result == "90-100%"
    
    def test_get_attendance_percentile_bin_zero(self):
        """Test percentile binning for zero attendance."""
        # Given: Attendance of 0%
        attendance_pct = 0.0
        
        # When: Getting percentile bin
        result = StudentAnalyticsService.get_attendance_percentile_bin(
            attendance_pct
        )
        
        # Then: Should return "0-10%"
        assert result == "0-10%"


# Multi-Course Enrollment Tests
class TestMultiCourseEnrollment:
    """Test business logic for students enrolled in multiple courses."""
    
    def test_calculate_overall_attendance_multiple_courses(self):
        """Test overall attendance calculation across multiple courses."""
        # Given: Student attended different percentages in 3 courses
        course_attendances = [
            {'attended': 18, 'total': 20},  # 90%
            {'attended': 8, 'total': 10},   # 80%
            {'attended': 15, 'total': 15},  # 100%
        ]
        
        # When: Calculating overall attendance
        result = StudentAnalyticsService.calculate_overall_attendance(
            course_attendances
        )
        
        # Then: Should return weighted average (41/45 = 91.11%)
        assert result == pytest.approx(91.111, rel=0.01)
    
    def test_calculate_overall_attendance_single_course(self):
        """Test overall attendance with single course enrollment."""
        # Given: Student in only one course
        course_attendances = [
            {'attended': 15, 'total': 20},  # 75%
        ]
        
        # When: Calculating overall attendance
        result = StudentAnalyticsService.calculate_overall_attendance(
            course_attendances
        )
        
        # Then: Should return 75.0%
        assert result == 75.0
    
    def test_calculate_overall_attendance_no_courses(self):
        """Test overall attendance with no course enrollment."""
        # Given: Student not enrolled in any courses
        course_attendances = []
        
        # When: Calculating overall attendance
        result = StudentAnalyticsService.calculate_overall_attendance(
            course_attendances
        )
        
        # Then: Should return 0.0
        assert result == 0.0
    
    def test_calculate_overall_average_marks_multiple_courses(self):
        """Test overall average marks calculation across multiple courses."""
        # Given: Student has different grades in 3 courses
        course_grades = [85.0, 90.0, 78.5]
        
        # When: Calculating overall average marks
        result = StudentAnalyticsService.calculate_overall_average_marks(course_grades)
        
        # Then: Should return average (84.5)
        assert result == pytest.approx(84.5, rel=0.01)
    
    def test_calculate_overall_average_marks_no_grades(self):
        """Test overall average marks with no grades."""
        # Given: Student has no grades yet
        course_grades = []
        
        # When: Calculating overall average marks
        result = StudentAnalyticsService.calculate_overall_average_marks(course_grades)
        
        # Then: Should return None
        assert result is None
    
    def test_calculate_course_load(self):
        """Test course load calculation (number of enrolled courses)."""
        # Given: Student enrolled in 3 courses
        enrolled_course_ids = [1, 2, 3]
        
        # When: Calculating course load
        result = StudentAnalyticsService.calculate_course_load(
            enrolled_course_ids
        )
        
        # Then: Should return 3
        assert result == 3
    
    def test_calculate_course_load_no_enrollment(self):
        """Test course load with no enrollment."""
        # Given: Student not enrolled in any courses
        enrolled_course_ids = []
        
        # When: Calculating course load
        result = StudentAnalyticsService.calculate_course_load(
            enrolled_course_ids
        )
        
        # Then: Should return 0
        assert result == 0
# Student Validation Tests


class TestStudentValidation:
    """Test student data validation business logic."""
    
    def test_validate_student_name_valid(self):
        """Test student name validation with valid input."""
        # Given: Valid first and last name
        first_name = "John"
        last_name = "Doe"
        
        # When: Validating student name
        result = StudentAnalyticsService.validate_student_name(
            first_name, last_name
        )
        
        # Then: Should return True
        assert result is True
    
    def test_validate_student_name_empty_first_name(self):
        """Test student name validation with empty first name."""
        # Given: Empty first name
        first_name = ""
        last_name = "Doe"
        
        # When: Validating student name
        result = StudentAnalyticsService.validate_student_name(
            first_name, last_name
        )
        
        # Then: Should return False
        assert result is False
    
    def test_validate_student_name_empty_last_name(self):
        """Test student name validation with empty last name."""
        # Given: Empty last name
        first_name = "John"
        last_name = ""
        
        # When: Validating student name
        result = StudentAnalyticsService.validate_student_name(
            first_name, last_name
        )
        
        # Then: Should return False
        assert result is False
    
    def test_validate_student_name_both_empty(self):
        """Test student name validation with both names empty."""
        # Given: Both names empty
        first_name = ""
        last_name = ""
        
        # When: Validating student name
        result = StudentAnalyticsService.validate_student_name(
            first_name, last_name
        )
        
        # Then: Should return False
        assert result is False
    
    def test_validate_student_name_whitespace_only(self):
        """Test student name validation with whitespace-only names."""
        # Given: Names with only whitespace
        first_name = "   "
        last_name = "   "
        
        # When: Validating student name
        result = StudentAnalyticsService.validate_student_name(
            first_name, last_name
        )
        
        # Then: Should return False
        assert result is False


# Sleep and Stress Calculation Tests

class TestSleepCalculation:
    """Test average sleep calculation business logic."""
    
    def test_calculate_average_sleep_with_multiple_entries(self):
        """Test average sleep calculation with multiple survey entries."""
        # Given: List of sleep hours from surveys
        sleep_hours = [7.5, 6.0, 8.0, 7.0]
        
        # When: Calculating average sleep
        result = StudentAnalyticsService.calculate_average_sleep(sleep_hours)
        
        # Then: Should return average (7.125)
        assert result == pytest.approx(7.125, rel=0.01)
    
    def test_calculate_average_sleep_no_entries(self):
        """Test average sleep with no survey entries."""
        # Given: Empty list of sleep hours
        sleep_hours = []
        
        # When: Calculating average sleep
        result = StudentAnalyticsService.calculate_average_sleep(sleep_hours)
        
        # Then: Should return None
        assert result is None
    
    def test_calculate_average_sleep_single_entry(self):
        """Test average sleep with single entry."""
        # Given: Single sleep hour entry
        sleep_hours = [8.5]
        
        # When: Calculating average sleep
        result = StudentAnalyticsService.calculate_average_sleep(sleep_hours)
        
        # Then: Should return that value
        assert result == 8.5


class TestStressCalculation:
    """Test average stress calculation business logic."""
    
    def test_calculate_average_stress_with_multiple_entries(self):
        """Test average stress calculation with multiple survey entries."""
        # Given: List of stress levels (1-5 scale)
        stress_levels = [3, 4, 2, 5, 3]
        
        # When: Calculating average stress
        result = StudentAnalyticsService.calculate_average_stress(stress_levels)
        
        # Then: Should return average (3.4)
        assert result == pytest.approx(3.4, rel=0.01)
    
    def test_calculate_average_stress_no_entries(self):
        """Test average stress with no survey entries."""
        # Given: Empty list of stress levels
        stress_levels = []
        
        # When: Calculating average stress
        result = StudentAnalyticsService.calculate_average_stress(stress_levels)
        
        # Then: Should return None
        assert result is None
    
    def test_calculate_average_stress_single_entry(self):
        """Test average stress with single entry."""
        # Given: Single stress level
        stress_levels = [4]
        
        # When: Calculating average stress
        result = StudentAnalyticsService.calculate_average_stress(stress_levels)
        
        # Then: Should return that value
        assert result == 4.0


# Weekly Attendance Tests (for time-series)


class TestWeeklyAttendancePercentage:
    """Test weekly attendance percentage calculation for time-series data."""
    
    def test_calculate_weekly_attendance_normal_case(self):
        """Test weekly attendance with sessions attended and scheduled."""
        # Given: Student attended 8 out of 10 sessions in a week
        sessions_attended = 8
        sessions_scheduled = 10
        
        # When: Calculating weekly attendance percentage
        result = StudentAnalyticsService.calculate_weekly_attendance_percentage(
            sessions_attended, sessions_scheduled
        )
        
        # Then: Should return 80.0%
        assert result == 80.0
    
    def test_calculate_weekly_attendance_no_sessions_scheduled(self):
        """Test weekly attendance when no sessions scheduled (e.g., reading week)."""
        # Given: No sessions scheduled this week
        sessions_attended = 0
        sessions_scheduled = 0
        
        # When: Calculating weekly attendance percentage
        result = StudentAnalyticsService.calculate_weekly_attendance_percentage(
            sessions_attended, sessions_scheduled
        )
        
        # Then: Should return None (to indicate no data point)
        assert result is None
    
    def test_calculate_weekly_attendance_perfect_attendance(self):
        """Test weekly attendance with perfect attendance."""
        # Given: Student attended all scheduled sessions
        sessions_attended = 12
        sessions_scheduled = 12
        
        # When: Calculating weekly attendance percentage
        result = StudentAnalyticsService.calculate_weekly_attendance_percentage(
            sessions_attended, sessions_scheduled
        )
        
        # Then: Should return 100.0%
        assert result == 100.0


# Cumulative Grade Tests (for time-series)


class TestCumulativeGradeCalculation:
    """Test cumulative grade average calculation up to a specific week."""
    
    def test_calculate_cumulative_grade_with_submissions(self):
        """Test cumulative grade average with multiple submissions."""
        # Given: List of grade percentages from submissions up to current week
        grades = [85.0, 92.0, 78.5, 88.0]
        
        # When: Calculating cumulative average grade
        result = StudentAnalyticsService.calculate_cumulative_average_grade(grades)
        
        # Then: Should return average (85.875)
        assert result == pytest.approx(85.875, rel=0.01)
    
    def test_calculate_cumulative_grade_no_submissions(self):
        """Test cumulative grade when no submissions yet."""
        # Given: Empty list of grades (no submissions yet)
        grades = []
        
        # When: Calculating cumulative average grade
        result = StudentAnalyticsService.calculate_cumulative_average_grade(grades)
        
        # Then: Should return None
        assert result is None
    
    def test_calculate_cumulative_grade_single_submission(self):
        """Test cumulative grade with single submission."""
        # Given: Single grade
        grades = [95.0]
        
        # When: Calculating cumulative average grade
        result = StudentAnalyticsService.calculate_cumulative_average_grade(grades)
        
        # Then: Should return that grade
        assert result == 95.0
        assert result == 4.0