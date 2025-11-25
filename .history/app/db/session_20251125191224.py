from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from base import Base

DATABASE_URL = "sqlite:///./pai_group.db"

engine = create_engine(DATABASE_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

def get_session():
    return SessionLocal()