from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional, List
from app.repositories.assignmentsubmission_repo import AssignmentSubmissionRepo 
from app.models.models import AssignmentSubmission

CRUD_Allowed_Role=['Admin','AI Course Director','Engineering Course Director']


class AssignmentSubmissionService:
    def __init__(self, session:Session):
        self.repo=AssignmentSubmissionRepo(session)

    def _CRUD_Allowed(self, Role:str)->bool:
        return Role in CRUD_Allowed_Role
        
    def _valid_AssignmentSubmission_ID(self, value:int)->Optional[int]:
        if isinstance(value,int):
            if value>0:
                return value
            else:
                return None
        return None
        
    def _valid_Assignment_ID(self, value:int)->Optional[int]:
        if isinstance(value,int):
            if value>0:
                return value
            else:
                return None
        return None

    def _valid_Student_ID(self, value:int)->Optional[int]:
        if isinstance(value,int):
            if value>0:
                return value
            else:
                return None
        return None
        
        
    def _valid_datetime(self, value:datetime)->Optional[datetime]:
        if value is None:
            return None
        if not isinstance(value, datetime):
            return None
        return value
        
    def _valid_grade(self, value:float)->Optional[float]:
        if isinstance(value,(int,float)):
            if 100>value>0: #with range limit
                return float(value)
            else:
                return None
        return None

    def create_assignmentsubmission(self, Role:str,Assignment_ID:int,Student_ID:int,SubmittedTime:datetime,GradePercentage:float)->Optional[int]:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(f"Role '{Role}' is not allowed to create assignmentsubmission")

        if self._valid_Assignment_ID(Assignment_ID) is None:
            raise ValueError(f"Invalid Assignment_ID: {Assignment_ID!r}")

        if self._valid_Student_ID(Student_ID) is None:
            raise ValueError(f"Invalid Student_ID: {Student_ID!r}")
            
        if self._valid_datetime(SubmittedTime) is None:
            raise ValueError(f"Invalid SubmittedTime: {SubmittedTime!r}")

        if self._valid_grade(GradePercentage) is None:
            raise ValueError(f"Invalid GradePercentage: {GradePercentage!r}")

        return self.repo.create(Assignment_ID, Student_ID, SubmittedTime, GradePercentage)

    def read_assignmentsubmission(self, Role:str, AssignmentSubmission_ID:int)->List[AssignmentSubmission]:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(f"Role '{Role}' is not allowed to read assignmentsubmission")

        if self._valid_AssignmentSubmission_ID(AssignmentSubmission_ID) is None:
            raise ValueError(f"Invalid AssignmentSubmission_ID: {AssignmentSubmission_ID!r}")

        read_as=self.repo.read(AssignmentSubmission_ID)
        if not read_as:
            raise LookupError(f"AssignmentSubmission ID {AssignmentSubmission_ID} not found" )

        return read_as

    def read_assignmentsubmission_by_assignment(self, Role:str, Assignment_ID:int)->List[AssignmentSubmission]:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(f"Role '{Role}' is not allowed to read assignmentsubmission")

        if self._valid_Assignment_ID(Assignment_ID) is None:
            raise ValueError(f"Invalid Assignment_ID: {Assignment_ID!r}")

        read_as=self.repo.read_by_assignment(Assignment_ID)
        if not read_as:
            raise LookupError(f"Assignment ID {Assignment_ID} not found" )

        return read_as

    def read_assignmentsubmission_by_student(self, Role:str, Student_ID:int)->List[AssignmentSubmission]:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(f"Role '{Role}' is not allowed to read assignmentsubmission")

        if self._valid_Student_ID(Student_ID) is None:
            raise ValueError(f"Invalid Student_ID: {Student_ID!r}")

        read_as=self.repo.read_by_student(Student_ID)
        if not read_as:
            raise LookupError(f"Student_ID {Student_ID} not found" )

        return read_as

    def read_assignmentsubmission_by_submission(self, Role:str, SubmittedTime:datetime)->List[AssignmentSubmission]:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(f"Role '{Role}' is not allowed to read assignmentsubmission")

        if self._valid_datetime(SubmittedTime) is None:
            raise ValueError(f"Invalid SubmittedTime: {SubmittedTime!r}")

        read_as=self.repo.read_by_submittedtime(SubmittedTime)
        if not read_as:
            raise LookupError(f"SubmittedTime {SubmittedTime} not found" )

        return read_as

    def read_assignmentsubmission_before_submission(self, Role:str, SubmittedTime:datetime)->List[AssignmentSubmission]:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(f"Role '{Role}' is not allowed to read assignmentsubmission")

        if self._valid_datetime(SubmittedTime) is None:
            raise ValueError(f"Invalid SubmittedTime: {SubmittedTime!r}")

        read_as= self.repo.read_before_submittedtime(SubmittedTime)
        if not read_as:
            raise LookupError(f"SubmittedTime {SubmittedTime} not found" )

        return read_as
            
    def read_assignmentsubmission_after_submission(self, Role:str, SubmittedTime:datetime)->List[AssignmentSubmission]:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(f"Role '{Role}' is not allowed to read assignmentsubmission")

        if self._valid_datetime(SubmittedTime) is None:
            raise ValueError(f"Invalid SubmittedTime: {SubmittedTime!r}")

        read_as=self.repo.read_after_submittedtime(SubmittedTime)
        if not read_as:
            raise LookupError(f"SubmittedTime {SubmittedTime} not found" )

        return read_as

    def read_assignmentsubmission_by_grade(self, Role:str, GradePercentage:float)->List[AssignmentSubmission]:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(f"Role '{Role}' is not allowed to read assignmentsubmission")

        if self._valid_grade(GradePercentage) is None:
            raise ValueError(f"Invalid GradePercentage: {GradePercentage!r}")

        read_as=self.repo.read_by_grade(GradePercentage)
        if not read_as:
            raise LookupError(f"GradePercentage {GradePercentage} not found" )

        return read_as

    def read_assignmentsubmission_lower_grade(self, Role:str, GradePercentage:float)->List[AssignmentSubmission]:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(f"Role '{Role}' is not allowed to read assignmentsubmission")

        if self._valid_grade(GradePercentage) is None:
            raise ValueError(f"Invalid GradePercentage: {GradePercentage!r}")

        read_as=self.repo.read_lower_grade(GradePercentage)
        if not read_as:
            raise LookupError(f"GradePercentage {GradePercentage} not found" )

        return read_as

    def read_assignmentsubmission_higher_grade(self, Role:str, GradePercentage:float)->List[AssignmentSubmission]:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(f"Role '{Role}' is not allowed to read assignmentsubmission")

        if self._valid_grade(GradePercentage) is None:
            raise ValueError(f"Invalid GradePercentage: {GradePercentage!r}")

        read_as=self.repo.read_higher_grade(GradePercentage)
        if not read_as:
            raise LookupError(f"GradePercentage {GradePercentage} not found" )

        return read_as

    def list_assignmentsubmission(self,Role:str)->List[AssignmentSubmission]:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(f"Role '{Role}' is not allowed to read assignmentsubmission")
            
        return self.repo.list_all()

    def update_assignmentsubmission(self, Role:str,AssignmentSubmission_ID:int,Assignment_ID:int,Student_ID:int,SubmittedTime:datetime,GradePercentage:float)->Optional[int]:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(f"Role '{Role}' is not allowed to update assignmentsubmission")

        if self._valid_Assignment_ID(Assignment_ID) is None:
            raise ValueError(f"Invalid Assignment_ID: {Assignment_ID!r}")

        if self._valid_Student_ID(Student_ID) is None:
            raise ValueError(f"Invalid Student_ID: {Student_ID!r}")
            
        if self._valid_datetime(SubmittedTime) is None:
            raise ValueError(f"Invalid SubmittedTime: {SubmittedTime!r}")

        if self._valid_grade(GradePercentage) is None:
            raise ValueError(f"Invalid GradePercentage: {GradePercentage!r}")

        if self._valid_AssignmentSubmission_ID(AssignmentSubmission_ID) is None:
            raise ValueError(f"Invalid AssignmentSubmission_ID: {AssignmentSubmission_ID!r}")

        as_up_id=self.repo.update(AssignmentSubmission_ID, Assignment_ID, Student_ID, SubmittedTime, GradePercentage)
        if as_up_id is None:
            raise LookupError(f"AssignmentSubmission ID {AssignmentSubmission_ID} not found" )
            
        return as_up_id

    def delete_assignmentsubmission(self, Role:str, AssignmentSubmission_ID:int)->Optional[int]:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(f"Role '{Role}' is not allowed to delete assignmentsubmission")

        if self._valid_AssignmentSubmission_ID(AssignmentSubmission_ID) is None:
            raise ValueError(f"Invalid AssignmentSubmission_ID: {AssignmentSubmission_ID!r}")

        as_del=self.repo.delete(AssignmentSubmission_ID)
        if as_del is False:
            raise LookupError(f"AssignmentSubmission_ID {AssignmentSubmission_ID} not found" )
            
        return as_del

    def delete_assignmentsubmission_by_assignment(self, Role:str, Assignment_ID:int)->Optional[int]:
        if self._CRUD_Allowed(Role) is False:
            raise PermissionError(f"Role '{Role}' is not allowed to delete assignmentsubmission")

        if self._valid_Assignment_ID(Assignment_ID) is None:
            raise ValueError(f"Invalid Assignment_ID: {Assignment_ID!r}")

        as_del=self.repo.delete_assignment(Assignment_ID)
        if as_del==0:
            raise LookupError(f"Assignment ID {Assignment_ID} not found" )
            
        return as_del
