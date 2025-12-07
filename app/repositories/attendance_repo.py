from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from app.models.models import Attendance, Module
from typing import List, Optional
from types import SimpleNamespace

class AttendanceRepo(BaseRepository):
    def __init__(self, session: Session):
        super().__init__(session, Attendance)

    def create(self, Module_ID: int, Student_ID: int, Week: int, SessionsAttended: int) -> int:
        new_attendance = Attendance(
            Module_ID=Module_ID,
            Student_ID=Student_ID,
            Week=Week,
            SessionsAttended=SessionsAttended)
        self.add(new_attendance)
        self.session.refresh(new_attendance)
        return new_attendance.Attendance_ID

    def read(self, Attendance_ID: int) -> Optional[Attendance]:
        return self.get_by_id(Attendance_ID)

    def read_by_module(self, Module_ID: int) -> List[Attendance]:
        return (self.session.query(Attendance).filter(Attendance.Module_ID == Module_ID).all())

    def read_by_student(self, Student_ID: int) -> List[Attendance]:
        return (self.session.query(Attendance).filter(Attendance.Student_ID == Student_ID).all())

    def read_by_week(self, Week: int) -> List[Attendance]:
        return (self.session.query(Attendance).filter(Attendance.Week == Week).all())

    def list_all(self) -> Attendance:
        return self.get_all()

    def update(self, Attendance_ID: int, Module_ID: int, Student_ID: int, Week: int, SessionsAttended: int) -> Optional[int]:
        attendance = self.get_by_id(Attendance_ID)
        if attendance is None:
            return None
        attendance.Module_ID = Module_ID
        attendance.Student_ID = Student_ID
        attendance.Week = Week
        attendance.SessionsAttended = SessionsAttended
        super().update(attendance)
        self.session.refresh(attendance)
        return attendance.Attendance_ID

    def delete(self, Attendance_ID: int) -> bool:
        attendance = self.get_by_id(Attendance_ID)
        if attendance is None:
            return False
        super().delete(attendance)
        return True

    def delete_by_module(self, Module_ID: int) -> int:
        attendance_module = self.session.query(Attendance).filter(
            Attendance.Module_ID == Module_ID).all()
        if attendance_module == []:
            return 0
        for attendance in attendance_module:
            self.session.delete(attendance)
        self.session.commit()
        return len(attendance_module)

    def delete_by_student(self, Student_ID: int) -> int:
        attendance_student = self.session.query(Attendance).filter(
            Attendance.Student_ID == Student_ID).all()
        if attendance_student == []:
            return 0
        for attendance in attendance_student:
            self.session.delete(attendance)
        self.session.commit()
        return len(attendance_student)

    def delete_by_week(self, Week: int) -> int:
        attendance_week = self.session.query(
            Attendance).filter(Attendance.Week == Week).all()
        if attendance_week == []:
            return 0
        for attendance in attendance_week:
            self.session.delete(attendance)
        self.session.commit()
        return len(attendance_week)

    def read_by_module_and_student(self, Module_ID: int, Student_ID: int) -> List[Attendance]:
        return self.session.query(Attendance).filter(
            Attendance.Module_ID == Module_ID,
            Attendance.Student_ID == Student_ID
        ).all()

    def read_by_student_and_week(self, Student_ID: int, Week: int) -> List[Attendance]:
        return self.session.query(Attendance).filter(
            Attendance.Student_ID == Student_ID,
            Attendance.Week == Week
        ).all()
    
    def get_all_attendance_data_join_module(self):
        stmt = (
            select(
                Attendance.Module_ID,
                Attendance.Student_ID,
                func.sum(Attendance.SessionsAttended).label("SessionsCount"),
                    Module.Weeks.label("MaxWeek"),
                    Module.SessionsPerWeek
            )
            .join(Module, Attendance.Module_ID == Module.Module_ID)
                # group by module and student so we get attendance per student per module
                .group_by(Attendance.Module_ID, Attendance.Student_ID, Module.SessionsPerWeek, Module.Weeks)
        )
        rows = self.session.execute(stmt).all()
        # Convert SQLAlchemy Row objects into simple objects with attributes
        results = []
        for r in rows:
            mapping = r._mapping if hasattr(r, '_mapping') else r
            results.append(SimpleNamespace(
                Module_ID=mapping.get('Module_ID'),
                Student_ID=mapping.get('Student_ID'),
                SessionsCount=mapping.get('SessionsCount'),
                MaxWeek=mapping.get('MaxWeek'),
                SessionsPerWeek=mapping.get('SessionsPerWeek')
            ))
        return results
    
    def compute_student_total_sessions(self):
        # Compute total attended and possible sessions per student across all modules
        attendance_rows = self.get_all_attendance_data_join_module()
        student_stats = {}

        for row in attendance_rows:
            sid = row.Student_ID
            attended = row.SessionsCount
            sessions = row.SessionsPerWeek * row.MaxWeek

            if sid not in student_stats:
                student_stats[sid] = {
                    "Student_ID": sid,
                    "TotalAttended": 0,
                    "TotalSessions": 0
                }

            student_stats[sid]["TotalAttended"] += attended
            student_stats[sid]["TotalSessions"] += sessions
        
        # Convert dict to list[SimpleNamespace]
        results = [
            SimpleNamespace(
                Student_ID=v["Student_ID"],
                TotalAttended=v["TotalAttended"],
                TotalSessions=v["TotalSessions"]
            )
            for v in student_stats.values()
        ]

        return results
