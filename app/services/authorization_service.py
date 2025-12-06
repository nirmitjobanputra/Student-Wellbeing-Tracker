import bcrypt
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session

from app.models.models import User, Role
from app.enums.user_role import UserRole
from app.repositories.authorization_repo import AuthorizationRepo


class AuthorizationService:
    def __init__(self, session: Session):
        self.session = session
        self.repo = AuthorizationRepo(session)

    def get_all_users(self) -> list:
        return self.session.query(User).all()

    def get_user_by_email(self, email: str) -> Optional[User]:
        return self.session.query(User).filter(User.Email == email).first()

    def get_user_role(self, email: str) -> Optional[str]:
        user = self.get_user_by_email(email)
        if user:
            role = self.session.query(Role).filter(
                Role.Role_ID == user.Role_ID).first()
            if role:
                return role.Name
        return None

    def verify_password(self, email: str, plain_password: str) -> bool:
        """
        Verify a user's password against the stored bcrypt hash.

        Args:
            email: The user's email address
            plain_password: The plaintext password to verify

        Returns:
            True if password matches, False otherwise
        """
        user = self.get_user_by_email(email)
        if user is None:
            return False

        try:
            return bcrypt.checkpw(
                plain_password.encode('utf-8'),
                user.Password.encode('utf-8')
            )
        except Exception:
            return False

    def build_credentials_config(self) -> Dict[str, Any]:
        """
        Build the credentials dictionary for streamlit-authenticator.

        Returns:
            Dictionary of credentials in streamlit-authenticator format
        """
        users = self.get_all_users()
        credentials = {'usernames': {}}

        for user in users:
            # Get the user's role
            role = self.session.query(Role).filter(
                Role.Role_ID == user.Role_ID).first()
            role_name = role.Name if role else 'Unknown'

            # Use email as username (without @ and . for the key)
            # But we'll use the full email as the username for login
            username_key = user.Email

            credentials['usernames'][username_key] = {
                'email': user.Email,
                'name': f"{user.First_Name} {user.Last_Name}",
                'first_name': user.First_Name,
                'last_name': user.Last_Name,
                'password': user.Password,  # Already hashed with bcrypt
                'roles': [role_name],
                'failed_login_attempts': 0,
                'logged_in': False
            }

        return credentials

    def get_full_auth_config(self, cookie_name: str = 'pai_auth_cookie',
                             cookie_key: str = 'pai_secret_key_2025',
                             cookie_expiry_days: int = 30) -> Dict[str, Any]:
        """
        Get complete config dictionary for streamlit-authenticator.

        Args:
            cookie_name: Name of the authentication cookie
            cookie_key: Secret key for signing the cookie
            cookie_expiry_days: Number of days before cookie expires

        Returns:
            Complete config dictionary
        """
        config = {
            'cookie': {
                'name': cookie_name,
                'key': cookie_key,
                'expiry_days': cookie_expiry_days
            },
            'credentials': self.build_credentials_config()
        }
        return config

    def _get_user_role_name(self, user: Optional[User]) -> Optional[str]:
        if user is None:
            return None
        # Accessing user.role might trigger lazy loading, which is fine with the session attached
        return user.role.Name if user.role else None

    def _is_admin(self, user: Optional[User]) -> bool:
        return self._get_user_role_name(user) == UserRole.ADMIN.value

    def _is_course_director(self, user: Optional[User]) -> bool:
        role_name = self._get_user_role_name(user)
        return role_name is not None and UserRole.is_course_director(role_name)

    def _is_wellbeing_officer(self, user: Optional[User]) -> bool:
        return self._get_user_role_name(user) == UserRole.WELLBEING_OFFICER.value

    def _student_exists(self, student_id: int) -> bool:
        return self.repo.student_exists(student_id)

    def _is_student_in_user_courses(self, user: User, student_id: int) -> bool:
        course_ids = self.repo.get_course_ids_by_user_id(user.User_ID)

        return self.repo.is_student_in_courses(student_id, course_ids)

    def can_access_student(self, user: Optional[User], student_id: int) -> bool:
        """
        Check if a user can access (view) a student's data.

        Args:
            user: The authenticated user (or None if unauthenticated)
            student_id: The ID of the student to access

        Returns:
            True if access is allowed, False otherwise
        """
        # Unauthenticated users cannot access any student
        if user is None:
            return False

        # Check if student exists
        if not self._student_exists(student_id):
            return False

        # Admin can access any student
        if self._is_admin(user):
            return True

        # Wellbeing Officer can access any student (read-only)
        if self._is_wellbeing_officer(user):
            return True

        # Course Director can only access students in their courses
        if self._is_course_director(user):
            return self._is_student_in_user_courses(user, student_id)

        # Default deny
        return False

    def can_create_student(self, user: Optional[User]) -> bool:
        # Unauthenticated users cannot create students
        if user is None:
            return False

        # Only Admin can create students
        return self._is_admin(user)

    def can_modify_student(self, user: Optional[User], student_id: int) -> bool:
        # Unauthenticated users cannot modify any student
        if user is None:
            return False

        # Check if student exists
        if not self._student_exists(student_id):
            return False

        # Admin can modify any student
        if self._is_admin(user):
            return True

        # Wellbeing Officer cannot modify students (read-only access)
        if self._is_wellbeing_officer(user):
            return False

        # Course Director can only modify students in their courses
        if self._is_course_director(user):
            return self._is_student_in_user_courses(user, student_id)

        # Default deny
        return False

    def can_access_wellbeing_data(self, user: Optional[User], student_id: int) -> bool:
        # Unauthenticated users cannot access wellbeing data
        if user is None:
            return False

        # Admin can access all wellbeing data
        if self._is_admin(user):
            return True

        # Wellbeing Officer can access all wellbeing data
        if self._is_wellbeing_officer(user):
            return True

        # Course Director can access wellbeing data for students in their courses
        if self._is_course_director(user):
            return self._is_student_in_user_courses(user, student_id)

        # Default deny
        return False

    def get_accessible_students(self, user: Optional[User]) -> List[int]:
        # Unauthenticated users get empty list
        if user is None:
            return []

        # Admin and Wellbeing Officer can access all students
        if self._is_admin(user) or self._is_wellbeing_officer(user):
            return self.repo.get_all_student_ids()

        # Course Director can only access students in their courses
        if self._is_course_director(user):
            course_ids = self.repo.get_course_ids_by_user_id(user.User_ID)
            return self.repo.get_student_ids_by_course_ids(course_ids)

        # Default empty list
        return []

    def get_accessible_modules(self, user: Optional[User]) -> List[int]:
        # Unauthenticated users get empty list
        if user is None:
            return []

        # Admin and Wellbeing Officer can access all modules
        if self._is_admin(user) or self._is_wellbeing_officer(user):
            return self.repo.get_all_module_ids()

        # Course Director can only access modules in their courses
        if self._is_course_director(user):
            course_ids = self.repo.get_course_ids_by_user_id(user.User_ID)
            return self.repo.get_module_ids_by_course_ids(course_ids)

        # Default empty list
        return []
