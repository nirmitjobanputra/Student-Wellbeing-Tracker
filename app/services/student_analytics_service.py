"""
Business logic for student analytics calcs
"""

from typing import List, Optional, Dict


class StudentAnalyticsService:
    
    # Attendance calculations
    
    @staticmethod
    def calculate_attendance_percentage(
        attended_sessions: int,
        total_sessions: int
    ) -> float:
        """Calculate attendance % for a student. Returns 0 if total_sessions is 0."""
        if total_sessions == 0:
            return 0.0
        
        return (attended_sessions / total_sessions) * 100
    
    @staticmethod
    def calculate_overall_attendance(
        course_attendances: List[Dict[str, int]]
    ) -> float:
        """Calculate overall attendance % across multiple courses."""
        if not course_attendances:
            return 0.0
        
        total_attended = sum(c['attended'] for c in course_attendances)
        total_sessions = sum(c['total'] for c in course_attendances)
        
        return StudentAnalyticsService.calculate_attendance_percentage(
            total_attended, total_sessions
        )
    
    # Grade calculations
    
    @staticmethod
    def calculate_average_grade(grades: List[float]) -> Optional[float]:
        """Calculate average grade from list. Returns None if empty."""
        if not grades:
            return None
        
        return sum(grades) / len(grades)
    
    @staticmethod
    def calculate_overall_average_marks(course_grades: List[float]) -> Optional[float]:
        """Calculate overall average marks across multiple courses."""
        return StudentAnalyticsService.calculate_average_grade(course_grades)
    
    # Course calculations
    
    @staticmethod
    def calculate_total_sessions(weeks: int, sessions_per_week: int) -> int:
        """Calculate total sessions for a course."""
        return weeks * sessions_per_week
    
    @staticmethod
    def calculate_course_load(enrolled_course_ids: List[int]) -> int:
        """Calculate number of enrolled courses."""
        return len(enrolled_course_ids)
    
    # Binning and grouping
    
    @staticmethod
    def get_attendance_percentile_bin(attendance_pct: float) -> str:
        """Return attendance bin label (e.g., '50-60%'). Bins are 10% increments."""
        attendance_pct = max(0.0, min(100.0, attendance_pct))
        bin_index = int(attendance_pct // 10)
        
        if bin_index == 10:  # 100% edge case
            bin_index = 9
        
        lower = bin_index * 10
        upper = lower + 10
        
        return f"{lower}-{upper}%"
    
    # Validation
    
    @staticmethod
    def validate_student_name(first_name: str, last_name: str) -> bool:
        """Validate both first and last name are non-empty after stripping whitespace."""
        first_name_valid = first_name.strip() != ""
        last_name_valid = last_name.strip() != ""
        
        return first_name_valid and last_name_valid
    
    # Sleep and Stress calculations
    
    @staticmethod
    def calculate_average_sleep(sleep_hours: List[float]) -> Optional[float]:
        """Calculate average sleep hours from list. Returns None if empty."""
        if not sleep_hours:
            return None
        
        return sum(sleep_hours) / len(sleep_hours)
    
    @staticmethod
    def calculate_average_stress(stress_levels: List[float]) -> Optional[float]:
        """Calculate average stress level from list. Returns None if empty."""
        if not stress_levels:
            return None
        
        return sum(stress_levels) / len(stress_levels)
    
    # Time-series calculations for weekly trends
    
    @staticmethod
    def calculate_weekly_attendance_percentage(
        sessions_attended: int,
        sessions_scheduled: int
    ) -> Optional[float]:
        """
        Calculate attendance % for a specific week.
        Returns None if no sessions were scheduled that week (e.g., reading week).
        """
        if sessions_scheduled == 0:
            return None
        
        return (sessions_attended / sessions_scheduled) * 100
    
    @staticmethod
    def calculate_cumulative_average_grade(grades: List[float]) -> Optional[float]:
        """
        Calculate cumulative average grade from submissions up to a given point.
        Returns None if no submissions yet.
        """
        if not grades:
            return None
        
        return sum(grades) / len(grades)