from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.models import Attendance
from typing import List, Optional

class AttendanceRepo(BaseRepository):
    def __init__(self, session: Session):
        super().__init__(session, Attendance)

    def create(self, Module_ID:int, Student_ID:int, Week:int, SessionsAttended:int)->int:
        new_attendance=Attendance( 
            Module_ID=Module_ID,
            Student_ID=Student_ID,
            Week=Week,
            SessionsAttended=SessionsAttended)
        self.add(new_attendance)
        self.session.refresh(new_attendance)
        return new_attendance.Attendance_ID

    def read(self, Attendance_ID:int)->Optional[Attendance]:
        return self.get_by_id(Attendance_ID)

    def read_by_module(self, Module_ID:int)->List[Attendance]:
        return (self.session.query(Attendance).filter(Attendance.Module_ID==Module_ID).all())

    def read_by_student(self, Student_ID:int)->List[Attendance]:
        return (self.session.query(Attendance).filter(Attendance.Student_ID==Student_ID).all())

    def read_by_week(self, Week:int)->List[Attendance]:
        return (self.session.query(Attendance).filter(Attendance.Week==Week).all())

    def list_all(self)->Attendance:
        return self.get_all()

    def update(self, Attendance_ID:int, Module_ID:int, Student_ID:int, Week:int, SessionsAttended:int)->Optional[int]:
        attendance=self.get_by_id(Attendance_ID)
        if attendance is None: 
            return None
        attendance.Module_ID=Module_ID
        attendance.Student_ID=Student_ID
        attendance.Week=Week
        attendance.SessionsAttended=SessionsAttended
        super().update(attendance)
        self.session.refresh(attendance)
        return attendance.Attendance_ID

    def delete(self, Attendance_ID:int)->bool:
        attendance=self.get_by_id(Attendance_ID)
        if attendance is None:
            return False
        super().delete(attendance)
        return True

    def delete_by_module(self, Module_ID:int)->int:
        attendance_module=self.session.query(Attendance).filter(Attendance.Module_ID==Module_ID).all()
        if attendance_module==[]:
            return 0
        for attendance in attendance_module:
            self.session.delete(attendance)
        self.session.commit()
        return len(attendance_module)
        
    def delete_by_student(self, Student_ID:int)->int:
        attendance_student=self.session.query(Attendance).filter(Attendance.Student_ID==Student_ID).all()
        if attendance_student==[]:
            return 0
        for attendance in attendance_student:
            self.session.delete(attendance)
        self.session.commit()
        return len(attendance_student)

    def delete_by_week(self,Week:int)->int:
        attendance_week=self.session.query(Attendance).filter(Attendance.Week==Week).all()
        if attendance_week==[]:
            return 0
        for attendance in attendance_week:
            self.session.delete(attendance)
        self.session.commit()
        return len(attendance_week)
