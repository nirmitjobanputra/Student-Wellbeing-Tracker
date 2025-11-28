from app.models.models import Base, Role, User, Course
import sqlite3
import bcrypt
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
import sys
import os
import uuid
from datetime import datetime, timezone

# Ensure project root is on sys.path
PROJECT_ROOT = os.path.dirname(__file__)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


# Add app directory to path to avoid conflict with app.py
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))


DB_NAME = 'pai_group.db'
DB_URL = f'sqlite:///{DB_NAME}'
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), 'schema.sql')

# ============================================================================
# HARDCODED TEST CREDENTIALS - For development/testing only
# ============================================================================
# These are the plaintext passwords for the seeded users.
# In production, these would never be stored in code.
TEST_CREDENTIALS = {
    'admin@warwick.ac.uk': 'admin123',
    'ai.director@warwick.ac.uk': 'director123',
    'eng.director@warwick.ac.uk': 'director123',
    'wellbeing@warwick.ac.uk': 'wellbeing123',
}
# ============================================================================


def get_now():
    return datetime.now(timezone.utc)


def get_uid():
    return str(uuid.uuid4())


def hash_password(plain_password: str) -> str:
    """Hash a password using bcrypt."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(plain_password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


def init_db():
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)

    conn = sqlite3.connect(DB_NAME)
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.close()

    engine = create_engine(DB_URL)
    Base.metadata.create_all(engine)
    print(f"Database {DB_NAME} initialized successfully")
    return engine


def seed_data(engine):
    Session = sessionmaker(bind=engine)
    session = Session()

    # Roles
    admin = Role(Role_ID=1, Name='Admin')
    ai_course_director = Role(Role_ID=2, Name='AI Course Director')
    engineering_course_director = Role(
        Role_ID=3, Name='Engineering Course Director')
    wellbeing_officer = Role(Role_ID=4, Name='Wellbeing Officer')
    session.add_all([admin, ai_course_director,
                    engineering_course_director, wellbeing_officer])

    # Users (one per role, with hashed passwords)
    admin_user = User(
        User_ID=1,
        Role_ID=1,  # Admin
        Email='admin@warwick.ac.uk',
        First_Name='Alice',
        Last_Name='Admin',
        Password=hash_password(TEST_CREDENTIALS['admin@warwick.ac.uk'])
    )

    ai_director_user = User(
        User_ID=2,
        Role_ID=2,  # AI Course Director
        Email='ai.director@warwick.ac.uk',
        First_Name='David',
        Last_Name='AI-Director',
        Password=hash_password(TEST_CREDENTIALS['ai.director@warwick.ac.uk'])
    )

    eng_director_user = User(
        User_ID=3,
        Role_ID=3,  # Engineering Course Director
        Email='eng.director@warwick.ac.uk',
        First_Name='Emma',
        Last_Name='Eng-Director',
        Password=hash_password(TEST_CREDENTIALS['eng.director@warwick.ac.uk'])
    )

    wellbeing_user = User(
        User_ID=4,
        Role_ID=4,  # Wellbeing Officer
        Email='wellbeing@warwick.ac.uk',
        First_Name='William',
        Last_Name='Wellbeing',
        Password=hash_password(TEST_CREDENTIALS['wellbeing@warwick.ac.uk'])
    )

    session.add_all([admin_user, ai_director_user,
                    eng_director_user, wellbeing_user])

    # Courses

    AI_course = Course(
        Course_ID=1,
        User_ID=2,  # AI Course Director
        Name='AI Course',
        TimeStampUTC_Create=get_now(),
        TimeStampUTC_Amend=get_now(),
        Course_UID=get_uid()
    )

    Engineering_course = Course(
        Course_ID=2,
        User_ID=3,  # Engineering Course Director
        Name='Engineering Course',
        TimeStampUTC_Create=get_now(),
        TimeStampUTC_Amend=get_now(),
        Course_UID=get_uid()
    )

    session.add_all([AI_course, Engineering_course])

    session.commit()
    print("Data successfully seeded.")
    print(f"Created {session.query(Role).count()} roles")
    print(f"Created {session.query(User).count()} users")
    session.close()


if __name__ == '__main__':
    engine = init_db()
    seed_data(engine)
