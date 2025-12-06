from sqlalchemy.orm import Session
from typing import Optional, List
from app.repositories.attendance_repo import AttendanceRepo
from app.models.models import Attendance


class AttendanceService:
    def __init__(self, session: Session):
        self.repo = AttendanceRepo(session)

    def _valid_Attendance_ID(self, value: int) -> Optional[int]:
        if isinstance(value, int):
            if value > 0:
                return value
            else:
                return None
            return None

    def _valid_Module_ID(self, value: int) -> Optional[int]:
        if isinstance(value, int):
            if value > 0:
                return value
            else:
                return None
        return None

    def _valid_Student_ID(self, value: int) -> Optional[int]:
        if isinstance(value, int):
            if value > 0:
                return value
            else:
                return None
        return None

    def _valid_Week(self, value: int) -> Optional[int]:
        if isinstance(value, int):
            if 0 < value < 13:
                return value
            else:
                return None
        return None

    def _valid_Sessions(self, value: int) -> Optional[int]:
        if isinstance(value, int):
            if 0 <= value < 4:
                return value
            else:
                return None
        return None

    # Create
    def create_attendance(self, Module_ID: int, Student_ID: int, Week: int, SessionsAttended: int) -> Optional[int]:

        if self._valid_Module_ID(Module_ID) is None:
            raise ValueError(f"Invalid Module_ID: {Module_ID!r}")

        if self._valid_Student_ID(Student_ID) is None:
            raise ValueError(f"Invalid Student_ID: {Student_ID!r}")

        if self._valid_Week(Week) is None:
            raise ValueError(f"Invalid Week: {Week!r}, should between 1-12")

        if self._valid_Sessions(SessionsAttended) is None:
            raise ValueError(
                f"Invalid SessionsAttended: {SessionsAttended!r}, should between 0-3")

        return self.repo.create(Module_ID, Student_ID, Week, SessionsAttended)

    # Read(in different ways)
    def read_attendance(self, Attendance_ID: int) -> Optional[List[Attendance]]:
        if self._valid_Attendance_ID(Attendance_ID) is None:
            raise ValueError(f"Invalid Attendance_ID: {Attendance_ID!r}")

        attendance_read = self.repo.read(Attendance_ID)
        if not attendance_read:
            raise LookupError(f"Attendance ID {Attendance_ID} not found")

        return attendance_read

    def read_attendance_by_module(self, Module_ID: int) -> Optional[List[Attendance]]:
        if self._valid_Module_ID(Module_ID) is None:
            raise ValueError(f"Invalid Module_ID: {Module_ID!r}")

        attendance_read = self.repo.read_by_module(Module_ID)
        if not attendance_read:
            raise LookupError(f"Module ID {Module_ID} not found")

        return attendance_read

    def read_attendance_by_student(self, Student_ID: int) -> Optional[List[Attendance]]:
        if self._valid_Student_ID(Student_ID) is None:
            raise ValueError(f"Invalid Student_ID: {Student_ID!r}")

        attendance_read = self.repo.read_by_student(Student_ID)
        if not attendance_read:
            raise LookupError(f"Student ID {Student_ID} not found")

        return attendance_read

    def read_attendance_by_week(self, Week: int) -> Optional[List[Attendance]]:
        if self._valid_Week(Week) is None:
            raise ValueError(f"Invalid Week: {Week!r}")

        attendance_read = self.repo.read_by_week(Week)
        if not attendance_read:
            raise LookupError(f"Week {Week} not found")

        return attendance_read

    def list_attendance(self) -> List[Attendance]:
        return self.repo.list_all()

    # Update
    def update_attendance(self, Attendance_ID: int, Module_ID: int, Student_ID: int, Week: int, SessionsAttended: int) -> Optional[int]:
        if self._valid_Attendance_ID(Attendance_ID) is None:
            raise ValueError(f"Invalid Attendance_ID: {Attendance_ID!r}")

        if self._valid_Module_ID(Module_ID) is None:
            raise ValueError(f"Invalid Module_ID: {Module_ID!r}")

        if self._valid_Student_ID(Student_ID) is None:
            raise ValueError(f"Invalid Student_ID: {Student_ID!r}")

        if self._valid_Week(Week) is None:
            raise ValueError(f"Invalid Week: {Week!r}, should between 1-12")

        if self._valid_Sessions(SessionsAttended) is None:
            raise ValueError(
                f"Invalid SessionsAttended: {SessionsAttended!r}, should between 0-3")

        attendance_up_id = self.repo.update(
            Attendance_ID, Module_ID, Student_ID, Week, SessionsAttended)
        if attendance_up_id is None:
            raise LookupError(f"Attendance ID {Attendance_ID} not found")

        return attendance_up_id

    def delete_attendance(self, Attendance_ID: int) -> bool:
        if self._valid_Attendance_ID(Attendance_ID) is None:
            raise ValueError(f"Invalid Attendance_ID: {Attendance_ID!r}")

        attendance_del = self.repo.delete(Attendance_ID)
        if attendance_del is False:
            raise LookupError(f"Attendance ID {Attendance_ID} not found")

        return attendance_del

    def delete_attendance_by_module(self, Module_ID: int) -> bool:
        if self._valid_Module_ID(Module_ID) is None:
            raise ValueError(f"Invalid Module_ID: {Module_ID!r}")

        attend_module_del = self.repo.delete_by_module(Module_ID)
        if attend_module_del == 0:
            raise LookupError(f"Module ID {Module_ID} not found")

        return attend_module_del

    def delete_attendance_by_student(self, Student_ID: int) -> bool:
        if self._valid_Student_ID(Student_ID) is None:
            raise ValueError(f"Invalid Student_ID: {Student_ID!r}")

        attend_student_del = self.repo.delete_by_student(Student_ID)
        if attend_student_del == 0:
            raise LookupError(f"Student ID {Student_ID} not found")

        return attend_student_del

    def delete_attendance_by_week(self, Week: int) -> bool:
        if self._valid_Week(Week) is None:
            raise ValueError(f"Invalid Week: {Week!r}")

        attend_week_del = self.repo.delete_by_week(Week)
        if attend_week_del == 0:
            raise LookupError(f"Week {Week} not found")

        if attend_week_del == 0:
            raise LookupError(f"Week {Week} not found")

        return attend_week_del

    def get_attendance_by_module_and_student(self, Module_ID: int, Student_ID: int) -> List[Attendance]:
        return self.repo.read_by_module_and_student(Module_ID, Student_ID)

    def get_attendance_by_student_and_week(self, Student_ID: int, Week: int) -> List[Attendance]:
        return self.repo.read_by_student_and_week(Student_ID, Week)
