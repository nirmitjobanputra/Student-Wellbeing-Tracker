import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys
import os

# Add parent directory to path to import models and seed_db
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))