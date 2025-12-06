from sqlalchemy.orm import Session
from typing import Optional
from app.repositories.students_repo import StudentsRepo
from app.models.models import Student

Max_Name_Length = 30


class StudentService:
    Del_Allowed_Roles = ['Admin']
    # Other roles are CRU allowed,but with no permittion of delete

    def __init__(self, session: Session):
        self.repo = StudentsRepo(session)

      # First make sure the name inputed is legal
    def _valid_name(self, value: str) -> Optional[str]:
        # as name is empty
        if value is None:
            return None
        # as name is inputed as '' or '  ' or'                      '
        if value.strip() == '':
            return None
        # as name is too long (over 30 characters)
        if len(value) > Max_Name_Length:
            return None
        return value

    # Also verify whether the student id is legal
    def _valid_studentID(self, value: int) -> Optional[int]:
        # It won't be empty, or error will be raised
        if isinstance(value, int):
            if value <= 0:
                return None
        else:
            return None
        return value

    def create_student(self, first_name: str, last_name: str) -> Optional[int]:
        if self._valid_name(first_name) is None:
            raise ValueError(f"Invalid first_name: {first_name!r}")
        if self._valid_name(last_name) is None:
            raise ValueError(f"Invalid last_name: {last_name!r}")
        student_id = self.repo.create(first_name.strip(), last_name.strip())
        return student_id

    def read_student(self, student_id: int) -> Optional[Student]:
        if self._valid_studentID(student_id) is None:
            raise ValueError(f"Invalid student_id: {student_id!r}")
        student = self.repo.read_by_id(student_id)
        if student is None:
            raise LookupError(f"Student with id {student_id} not found")
        return student

    def update_student(self, student_id: int, first_name: str, last_name: str) -> Optional[int]:
        # Verify whether id in the table or not
        if self._valid_studentID(student_id) is None:
            raise ValueError(f"Invalid student_id: {student_id!r}")
        if self._valid_name(first_name) is None:
            raise ValueError(f"Invalid first_name: {first_name!r}")
        if self._valid_name(last_name) is None:
            raise ValueError(f"Invalid last_name: {last_name!r}")
        updated_student = self.repo.update(student_id, first_name, last_name)
        if updated_student is None:
            raise LookupError(f"Student with id {student_id} not found")
        return updated_student

    def get_all_students(self) -> list:
        return self.repo.list_all_student()

    def delete_student(self, Role: str, student_id: int):
        # Add a role verify, this works only for seleting students
        if Role not in self.Del_Allowed_Roles:
            raise PermissionError(
                f"Role '{Role}' is not allowed to delete students")
        if self._valid_studentID(student_id) is None:
            raise ValueError(f"Invalid student_id: {student_id!r}")
        student_delete = self.repo.delete(student_id)
        if student_delete is False:
            raise LookupError(f"Student with id {student_id} not found")
        return True
