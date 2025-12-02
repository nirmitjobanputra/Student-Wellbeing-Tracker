from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional, List
from app.repositories.attendance_repo import AttendanceRepo 
from app.models.models import Attendance

class AttendanceService:
    def __init__(self, session:Session):
        self.repo=AttendanceRepo(session)