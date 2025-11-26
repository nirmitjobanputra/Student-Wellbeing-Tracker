"""
Test suite for the Authentication Service module.

Tests cover:
- Correct credentials return user role
- Incorrect credentials fail authentication
- Password verification works correctly
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys
import os

# Add parent directory to path to import modules
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, root_dir)

from app.models.models import Base, Role, User
from app.auth.auth_service import AuthService
from seed_db import seed_data, TEST_CREDENTIALS


# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture
def test_db_path(tmp_path):
    """Create a temporary database file path for testing."""
    return str(tmp_path / "test_auth.db")


@pytest.fixture
def auth_service(test_db_path):
    """Create a seeded test database and return an AuthService instance."""
    db_url = f'sqlite:///{test_db_path}'
    engine = create_engine(db_url)
    Base.metadata.create_all(engine)
    seed_data(engine)
    return AuthService(db_path=test_db_path)


# ============================================================================
# Authentication Tests
# ============================================================================

def test_correct_credentials_return_user_role(auth_service):
    """Test that correct credentials return the user's role."""
    # Test each user with correct credentials
    expected_roles = {
        'admin@warwick.ac.uk': 'Admin',
        'ai.director@warwick.ac.uk': 'AI Course Director',
        'eng.director@warwick.ac.uk': 'Engineering Course Director',
        'wellbeing@warwick.ac.uk': 'Wellbeing Officer'
    }
    
    for email, expected_role in expected_roles.items():
        password = TEST_CREDENTIALS[email]
        
        # Verify password is correct
        is_valid = auth_service.verify_password(email, password)
        assert is_valid is True, f"Password should be valid for '{email}'"
        
        # Get role after successful authentication
        role = auth_service.get_user_role(email)
        assert role == expected_role, f"Role should be '{expected_role}' for '{email}'"


def test_incorrect_password_fails_authentication(auth_service):
    """Test that incorrect password fails authentication."""
    is_valid = auth_service.verify_password('admin@warwick.ac.uk', 'wrongpassword')
    assert is_valid is False, "Authentication should fail with wrong password"


def test_nonexistent_user_fails_authentication(auth_service):
    """Test that non-existent user fails authentication."""
    is_valid = auth_service.verify_password('fake@warwick.ac.uk', 'anypassword')
    assert is_valid is False, "Authentication should fail for non-existent user"


def test_nonexistent_user_returns_no_role(auth_service):
    """Test that non-existent user returns None for role."""
    role = auth_service.get_user_role('fake@warwick.ac.uk')
    assert role is None, "Role should be None for non-existent user"


# ============================================================================
# Credentials Config Tests (for streamlit-authenticator)
# ============================================================================

def test_credentials_config_contains_all_users(auth_service):
    """Test that credentials config contains all seeded users."""
    config = auth_service.build_credentials_config()
    
    assert 'usernames' in config
    
    for email in TEST_CREDENTIALS.keys():
        assert email in config['usernames'], f"User '{email}' should be in credentials config"


def test_credentials_config_includes_roles(auth_service):
    """Test that credentials config includes user roles."""
    config = auth_service.build_credentials_config()
    
    # Check admin user has correct role in config
    admin_config = config['usernames']['admin@warwick.ac.uk']
    assert 'roles' in admin_config
    assert 'Admin' in admin_config['roles']


def test_credentials_config_passwords_are_hashed(auth_service):
    """Test that passwords in config are hashed, not plaintext."""
    config = auth_service.build_credentials_config()
    
    for email, plaintext in TEST_CREDENTIALS.items():
        stored_password = config['usernames'][email]['password']
        assert stored_password != plaintext, f"Password for '{email}' should be hashed"
        assert stored_password.startswith('$2'), f"Password should be bcrypt hash"
