import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys
import os
import bcrypt

# Add parent directory to path to import seed_db
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(root_dir)
# Add app directory to path to import models (avoiding app.py conflict)
sys.path.append(os.path.join(root_dir, 'app'))

from app.models.models import Base, Role, User
from seed_db import seed_data, TEST_CREDENTIALS

@pytest.fixture
def db_session():
    # Use in-memory SQLite database for testing - this is used for SQLAlchemy to specify to use 
    # SQLite driver and create database in RAM rather than writing it onto the disk.
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


# ============================================================================
# Role Seeding Tests

def test_role_seeding(db_session):
    """Test that Role table is correctly seeded by seed_data."""
    # Run seed_data using the engine bound to the session
    seed_data(db_session.bind)

    # Verify roles are present
    stored_roles = db_session.query(Role).all()
    assert len(stored_roles) > 0, "Role table should not be empty after seeding"

# ============================================================================
# User Seeding Tests

def test_user_seeding(db_session):
    """Test that User table is correctly seeded by seed_data."""
    seed_data(db_session.bind)

    stored_users = db_session.query(User).all()
    assert len(stored_users) > 0, "User table should not be empty after seeding"

def test_passwords_are_hashed(db_session):
    """Test that passwords are stored as bcrypt hashes, not plaintext."""
    seed_data(db_session.bind)
    
    for email, plaintext_password in TEST_CREDENTIALS.items():
        user = db_session.query(User).filter(User.Email == email).first()
        assert user is not None, f"User with email '{email}' should exist"
        
        # Password should NOT be stored as plaintext
        assert user.Password != plaintext_password, \
            f"Password for '{email}' should be hashed, not plaintext"
        
        # Password should be a bcrypt hash (starts with $2b$ or $2a$)
        assert user.Password.startswith('$2'), \
            f"Password for '{email}' should be a bcrypt hash"

def test_passwords_can_be_verified(db_session):
    """Test that stored hashed passwords can be verified against plaintext."""
    seed_data(db_session.bind)
    
    for email, plaintext_password in TEST_CREDENTIALS.items():
        user = db_session.query(User).filter(User.Email == email).first()
        assert user is not None, f"User with email '{email}' should exist"
        
        # Verify the password using bcrypt
        is_valid = bcrypt.checkpw(
            plaintext_password.encode('utf-8'),
            user.Password.encode('utf-8')
        )
        assert is_valid, f"Password verification should succeed for '{email}'"

def test_wrong_password_fails_verification(db_session):
    """Test that incorrect passwords fail verification."""
    seed_data(db_session.bind)
    
    user = db_session.query(User).filter(User.Email == 'admin@warwick.ac.uk').first()
    assert user is not None, "Admin user should exist"
    
    # Try to verify with wrong password
    is_valid = bcrypt.checkpw(
        'wrongpassword'.encode('utf-8'),
        user.Password.encode('utf-8')
    )
    assert not is_valid, "Wrong password should fail verification"