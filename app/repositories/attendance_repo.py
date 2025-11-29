from repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import func, select
from app.models.models import Attendance, Module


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
            .group_by(Attendance.Module_ID)
        )
        result = self.session.execute(stmt).first()
        return result
