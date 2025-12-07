from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional, List
from app.repositories.assignment_repo import AssignmentRepo
from app.repositories.assignmentsubmission_repo import AssignmentSubmissionRepo
from app.models.models import Assignment

CRUD_Allowed_Role = ['Admin', 'AI Course Director',
                     'Engineering Course Director']


class AssignmentService:
    def __init__(self, session: Session):
        self.repo = AssignmentRepo(session)
        self.submission_repo = AssignmentSubmissionRepo(session)

    def _CRUD_Allowed(self, Role: str) -> bool:
        return Role in CRUD_Allowed_Role

    def _valid_Assignment_ID(self, value: int) -> Optional[int]:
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

    def _valid_Name(self, value: str) -> Optional[str]:
        if not isinstance(value, str):  # None is not str indeed, no need to mention it alone
            return None
        if value.strip() == '':
            return None
        return value

    def _valid_datetime(self, value: datetime) -> Optional[datetime]:
        if value is None:
            return None
        if not isinstance(value, datetime):
            return None
        return datetime

    def create_assignment(self, Role: str, Module_ID: int, Name: str, Deadline: datetime) -> int:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(
                f"Role '{Role}' is not allowed to create assignments")

        if self._valid_Module_ID(Module_ID) is None:
            raise ValueError(f"Invalid Module_ID: {Module_ID!r}")

        if self._valid_Name(Name) is None:
            raise ValueError(f"Invalid Name: {Name!r}")

        if self._valid_datetime(Deadline) is None:
            raise ValueError(f"Invalid Deadline: {Deadline!r}")

        return self.repo.create(Module_ID, Name, Deadline)

    def read_assignment(self, Role: str, Assignment_ID: int) -> List[Assignment]:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(
                f"Role '{Role}' is not allowed to read assignments")

        if self._valid_Assignment_ID(Assignment_ID) is None:
            raise ValueError(f"Invalid Assignment_ID: {Assignment_ID!r}")

        assignment_read = self.repo.read(Assignment_ID)
        if assignment_read is None:
            return None

        return assignment_read

    def read_assignment_by_module(self, Role: str, Module_ID: int) -> List[Assignment]:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(
                f"Role '{Role}' is not allowed to read assignment by module")

        if self._valid_Module_ID(Module_ID) is None:
            raise ValueError(f"Invalid Module_ID: {Module_ID!r}")

        return self.repo.read_by_module(Module_ID)

    def read_assignment_on_deadline(self, Role: str, Deadline: datetime) -> List[Assignment]:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(
                f"Role '{Role}' is not allowed to read assignments")

        if self._valid_datetime(Deadline) is None:
            raise ValueError(f"Invalid Deadline: {Deadline!r}")

        return self.repo.read_on_deadline(Deadline)

    def read_assignment_before_deadline(self, Role: str, Deadline: datetime) -> List[Assignment]:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(
                f"Role '{Role}' is not allowed to read assignments")

        if self._valid_datetime(Deadline) is None:
            raise ValueError(f"Invalid Deadline: {Deadline!r}")

        return self.repo.read_before_deadline(Deadline)

    def read_assignment_after_deadline(self, Role: str, Deadline: datetime) -> List[Assignment]:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(
                f"Role '{Role}' is not allowed to read assignments")

        if self._valid_datetime(Deadline) is None:
            raise ValueError(f"Invalid Deadline: {Deadline!r}")

        return self.repo.read_after_deadline(Deadline)

    def list_assignment(self, Role: str) -> Assignment:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(
                f"Role '{Role}' is not allowed to read assignments")

        return self.repo.list_all()

    def update_assignment(self, Role: str, Assignment_ID: int, Module_ID: int, Name: str, Deadline: datetime) -> Optional[int]:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(
                f"Role '{Role}' is not allowed to update assignments")

        if self._valid_Assignment_ID(Assignment_ID) is None:
            raise ValueError(f"Invalid Assignment_ID: {Assignment_ID!r}")

        if self._valid_Module_ID(Module_ID) is None:
            raise ValueError(f"Invalid Module_ID: {Module_ID!r}")

        if self._valid_Name(Name) is None:
            raise ValueError(f"Invalid Name: {Name!r}")

        if self._valid_datetime(Deadline) is None:
            raise ValueError(f"Invalid Deadline: {Deadline!r}")

        assignment_up_id = self.repo.update(
            Assignment_ID, Module_ID, Name, Deadline)
        if assignment_up_id is None:
            raise LookupError(f"Assignment ID {Assignment_ID} not found")

        return assignment_up_id

   
    def delete_assignment(self, Role: str, Assignment_ID: int) -> bool:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(
                f"Role '{Role}' is not allowed to delete assignments"
            )
        if self._valid_Assignment_ID(Assignment_ID) is None:
            raise ValueError(f"Invalid Assignment_ID: {Assignment_ID!r}")
        try:
            self.submission_repo.delete_assignment(Assignment_ID)
        except Exception:
            pass
        assignment_del = self.repo.delete(Assignment_ID)
        if assignment_del is False:
            raise LookupError(f"Assignment ID {Assignment_ID} not found")
        return assignment_del

    def delete_assignment_by_module(self, Role: str, Module_ID: int) -> bool:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(
                f"Role '{Role}' is not allowed to delete assignments")

        if self._valid_Module_ID(Module_ID) is None:
            raise ValueError(f"Invalid Module_ID: {Module_ID!r}")

        assign_module_del = self.repo.delete_by_module(Module_ID)
        if assign_module_del == 0:
            raise LookupError(f"Module ID {Module_ID} not found")

        if assign_module_del == 0:
            raise LookupError(f"Module ID {Module_ID} not found")

        return assign_module_del

    def get_submissions(self, Role: str, Student_ID: int, Assignment_IDs: List[int]) -> List:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(
                f"Role '{Role}' is not allowed to read submissions")

        return self.submission_repo.read_by_student_and_assignments(Student_ID, Assignment_IDs)

    def get_submissions_by_student(self, Role: str, Student_ID: int) -> List:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(
                f"Role '{Role}' is not allowed to read submissions")

        return self.submission_repo.read_by_student(Student_ID)

    def get_submissions_by_student_before_date(self, Role: str, Student_ID: int, Date: datetime) -> List:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(
                f"Role '{Role}' is not allowed to read submissions")

        return self.submission_repo.read_by_student_before_date(Student_ID, Date)