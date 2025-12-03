"""User role enum for role-based access control."""

from enum import Enum


class UserRole(Enum):
    """Enumeration of user roles in the system."""

    ADMIN = 'Admin'
    AI_COURSE_DIRECTOR = 'AI Course Director'
    ENGINEERING_COURSE_DIRECTOR = 'Engineering Course Director'
    WELLBEING_OFFICER = 'Wellbeing Officer'

    @classmethod
    def is_course_director(cls, role_name: str) -> bool:
        """Check if the role name corresponds to a course director role."""
        return role_name in (
            cls.AI_COURSE_DIRECTOR.value,
            cls.ENGINEERING_COURSE_DIRECTOR.value
        )
