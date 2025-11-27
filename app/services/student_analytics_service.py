"""
Business logic for student analytics calculations.
Separated from views for testability and reusability.

TDD Approach: This file contains method stubs.
Tests are written first and will fail. Then implement each method to pass tests.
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
        pass
    
    @staticmethod
    def calculate_overall_attendance(
        module_attendances: List[Dict[str, int]]
    ) -> float:
        """Calculate overall attendance % across multiple modules."""
        pass
    
    # Grade calculations
    
    @staticmethod
    def calculate_average_grade(grades: List[float]) -> Optional[float]:
        """Calculate average grade from list. Returns None if empty."""
        pass
    
    @staticmethod
    def calculate_overall_average_marks(module_grades: List[float]) -> Optional[float]:
        """Calculate overall average marks across multiple modules."""
        pass
    
    # Module calculations
    
    @staticmethod
    def calculate_total_sessions(weeks: int, sessions_per_week: int) -> int:
        """Calculate total sessions for a module."""
        pass
    
    @staticmethod
    def calculate_module_load(enrolled_module_ids: List[int]) -> int:
        """Calculate number of enrolled modules."""
        pass
    
    # Binning and grouping
    
    @staticmethod
    def get_attendance_percentile_bin(attendance_pct: float) -> str:
        """Return attendance bin label (e.g., '50-60%'). Bins are 10% increments."""
        pass
    
    # Validation
    
    @staticmethod
    def validate_student_name(first_name: str, last_name: str) -> bool:
        """Validate both first and last name are non-empty after stripping whitespace."""
        pass