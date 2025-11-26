"""
Authentication Service Module

This module provides authentication functionality by:
1. Loading users from the SQLite database
2. Building the credentials config dict for streamlit-authenticator
3. Verifying passwords using bcrypt
4. Looking up user roles after authentication
"""

import bcrypt
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from typing import Optional, Dict, Any
import os
import sys

# Ensure project root is on sys.path for imports
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app.models.models import User, Role


class AuthService:
    """
    Service class for handling user authentication.
    
    Loads users from the database and provides methods for:
    - Building streamlit-authenticator config
    - Verifying passwords
    - Getting user roles
    """
    
    def __init__(self, db_path: str = None):
        """
        Initialize the AuthService with a database connection.
        
        Args:
            db_path: Path to the SQLite database file. 
                     Defaults to 'pai_group.db' in project root.
        """
        if db_path is None:
            db_path = os.path.join(PROJECT_ROOT, 'pai_group.db')
        
        self.db_url = f'sqlite:///{db_path}'
        self.engine = create_engine(self.db_url)
        self.Session = sessionmaker(bind=self.engine)
    
    def get_all_users(self) -> list:
        """
        Retrieve all users from the database.
        
        Returns:
            List of User objects
        """
        session = self.Session()
        try:
            users = session.query(User).all()
            return users
        finally:
            session.close()
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """
        Retrieve a user by their email address.
        
        Args:
            email: The user's email address
            
        Returns:
            User object if found, None otherwise
        """
        session = self.Session()
        try:
            user = session.query(User).filter(User.Email == email).first()
            return user
        finally:
            session.close()
    
    def get_user_role(self, email: str) -> Optional[str]:
        """
        Get the role name for a user by their email.
        
        Args:
            email: The user's email address
            
        Returns:
            Role name string if found, None otherwise
        """
        session = self.Session()
        try:
            user = session.query(User).filter(User.Email == email).first()
            if user:
                role = session.query(Role).filter(Role.Role_ID == user.Role_ID).first()
                if role:
                    return role.Name
            return None
        finally:
            session.close()
    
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
        
        Streamlit-authenticator expects credentials in this format:
        {
            'usernames': {
                'username1': {
                    'email': 'email@example.com',
                    'name': 'Full Name',
                    'password': 'hashed_password',
                    'roles': ['role1']
                }
            }
        }
        
        We use email as the username for simplicity.
        
        Returns:
            Dictionary of credentials in streamlit-authenticator format
        """
        session = self.Session()
        try:
            users = session.query(User).all()
            credentials = {'usernames': {}}
            
            for user in users:
                # Get the user's role
                role = session.query(Role).filter(Role.Role_ID == user.Role_ID).first()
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
        finally:
            session.close()
    
    def get_full_auth_config(self, cookie_name: str = 'pai_auth_cookie',
                              cookie_key: str = 'pai_secret_key_2025',
                              cookie_expiry_days: int = 30) -> Dict[str, Any]:
        """
        
        Generally speaking we shouldn't hardcode these cookie values, for security reasons
        but it is necessary for this prototype

        Args:
            cookie_name: Name of the authentication cookie
            cookie_key: Secret key for signing the cookie
            cookie_expiry_days: Number of days before cookie expires
            
        Returns:
            Complete config dictionary for streamlit-authenticator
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
