from repositories.base_repo import BaseRepository
from sqlalchemy.orm import Session
from sqlalchemy import func, select
from app.models.models import Attendance


class AttendanceRepo(BaseRepository):

    def __init__(self, session: Session):
        super().__init__(session, Attendance)

    def get_attendance_count_by_student_id(self, student_id: int):
        stmt = (
            select(
                Attendance.Module_ID,
                func.sum(Attendance.SessionsAttended).label("SessionsCount"),
                func.max(Attendance.Week).label("MaxWeek")
            )
            .where(Attendance.Student_ID == student_id)
            .group_by(Attendance.Module_ID)
        )
        result = self.session.execute(stmt).first()
        return result
