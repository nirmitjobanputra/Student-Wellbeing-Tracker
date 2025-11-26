import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys
import os

# Add parent directory to path to import seed_db
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(root_dir)
# Add app directory to path to import models (avoiding app.py conflict)
sys.path.append(os.path.join(root_dir, 'app'))

from models.models import Base, Role
from seed_db import seed_data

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

def test_role_seeding(db_session):
    """Test that Role table is correctly seeded by seed_data."""
    # Run seed_data using the engine bound to the session
    seed_data(db_session.bind)

    # Verify roles are present
    stored_roles = db_session.query(Role).all()
    assert len(stored_roles) > 0, "Role table should not be empty after seeding"