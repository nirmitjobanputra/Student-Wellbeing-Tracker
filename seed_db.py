from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os
import sqlite3
from models import Base, Role

DB_NAME = 'pai_group.db'
DB_URL = f'sqlite:///{DB_NAME}'

SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "schema.sql")

def init_db():
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)
    
    conn = sqlite3.connect(DB_NAME)
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.close()

    engine = create_engine(DB_URL)
    print(f"Database {DB_NAME} initialised successfully")
    return engine

def seed_data(engine):
    Session = sessionmaker(bind=engine)
    session = Session()
    
    # Roles
    admin = Role(Role_ID=1, Name='Admin')
    ai_course_director = Role(Role_ID=2, Name='AI Course Director')
    engineering_course_director = Role(Role_ID=3, Name='Engineering Course Director')
    wellbeing_officer = Role(Role_ID=4, Name='Wellbeing Officer')
    session.add_all([admin, ai_course_director, engineering_course_director, wellbeing_officer])
    
    session.commit()
    print("Data successfully seeded.")
    session.close()

if __name__ == '__main__':
    engine = init_db()
    seed_data(engine)
