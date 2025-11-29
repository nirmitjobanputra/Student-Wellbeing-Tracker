from app.repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import func, select
from app.models.models import Attendance, Module
from types import SimpleNamespace


class AttendanceRepo(BaseRepository):

    def __init__(self, session: Session):
        super().__init__(session, Attendance)

    def get_all_attendance_data_join_module(self):
        stmt = (
            select(
                Attendance.Module_ID,
                Attendance.Student_ID,
                func.sum(Attendance.SessionsAttended).label("SessionsCount"),
                func.max(Attendance.Week).label("MaxWeek"),
                Module.SessionsPerWeek
            )
            .join(Module, Attendance.Module_ID == Module.Module_ID)
            # group by module and student so we get attendance per student per module
            .group_by(Attendance.Module_ID, Attendance.Student_ID, Module.SessionsPerWeek)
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
