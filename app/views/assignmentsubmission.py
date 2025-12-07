import streamlit as st
import pandas as pd
from datetime import datetime, time
from typing import Optional

from app.db.database import Database
from app.services.assignmentsubmission_service import AssignmentSubmissionService
from app.services.assignment_service import AssignmentService
from app.services.students_service import StudentService
from app.services.user_service import UserService


ALLOWED_ROLES = ["Admin", "AI Course Director", "Engineering Course Director"]


def render(db: Database, current_user_id: Optional[int] = None):
    st.subheader("Assignment Submissions")

    with st.expander("Add New Submission", expanded=True):
        with db.get_session() as session:
            user_service = UserService(session)
            current_user = None
            role_name = "Guest"
            assignment_service = AssignmentService(session)
            student_service = StudentService(session)
            if current_user_id is not None:
                try:
                    current_user = user_service.read_user(current_user_id)
                    if getattr(current_user, "role", None) is not None:
                        role_name = current_user.role.Name
                except LookupError:
                    current_user = None
            submission_service = AssignmentSubmissionService(session)
            can_manage = role_name in ALLOWED_ROLES
            try:
                assignments = assignment_service.list_assignment(role_name)
            except PermissionError as e:
                st.error(str(e))
                assignments = []

            students = student_service.get_all_students()

            ass_ids = [a.Assignment_ID for a in assignments]
            ass_labels = {
                a.Assignment_ID: f"{a.Assignment_ID} - {a.Name}" for a in assignments
            }

            stu_ids = [s.Student_ID for s in students]
            stu_labels = {
                s.Student_ID: f"{s.Student_ID} - {s.First_Name} {s.Last_Name}"
                for s in students
            }

        with st.form("create_submission_form"):
            selected_ass_id = st.selectbox(
                "Assignment",
                options=ass_ids,
                format_func=lambda aid: ass_labels.get(aid, str(aid)),
            )
            selected_student_id = st.selectbox(
                "Student",
                options=stu_ids,
                format_func=lambda sid: stu_labels.get(sid, str(sid)),
            )

            submitted_date = st.date_input("Submitted date")
            submitted_time = st.time_input(
                "Submitted time", value=time(12, 0)
            )

            grade = st.number_input(
                "Grade percentage",
                min_value=0.1,
                max_value=99.9,
                value=50.0,
                step=0.1,
            )

            submitted_create = st.form_submit_button("Create")

        if submitted_create:
            submitted_dt = datetime.combine(submitted_date, submitted_time)
            with db.get_session() as session:
                submission_service = AssignmentSubmissionService(session)
                try:
                    new_id = submission_service.create_assignmentsubmission(
                        role_name,
                        selected_ass_id,
                        selected_student_id,
                        submitted_dt,
                        grade,
                    )
                    session.commit()
                except (PermissionError, ValueError) as e:
                    st.error(f"Error creating submission: {e}")
                else:
                    st.success(
                        f"Submission created successfully (ID={new_id})."
                    )
                    st.rerun()
                    
    with st.expander("List Submission", expanded=True):
        with db.get_session() as session:
            try:
                submissions = submission_service.list_assignmentsubmission(role_name)
            except PermissionError as e:
                st.error(str(e))
                submissions = []
    
            if submissions:
                rows = []
                for sub in submissions:
                    assignment = getattr(sub, "assignment", None)
                    student = getattr(sub, "student", None)
    
                    assignment_label = (
                        f"{assignment.Assignment_ID} - {assignment.Name}"
                        if assignment is not None
                        else f"{sub.Assignment_ID}"
                    )
                    student_label = (
                        f"{student.Student_ID} - {student.First_Name} {student.Last_Name}"
                        if student is not None
                        else f"{sub.Student_ID}"
                    )
    
                    rows.append(
                        {
                            "Submission_ID": sub.AssignmentSubmission_ID,
                            "Assignment": assignment_label,
                            "Student": student_label,
                            "Submitted Time": sub.SubmittedTime.strftime(
                                "%Y-%m-%d %H:%M"
                            )
                            if sub.SubmittedTime
                            else "",
                            "Grade %": sub.GradePercentage,
                        }
                    )
    
                df = pd.DataFrame(rows)
                st.dataframe(df, hide_index=True, use_container_width=True)
                st.info(f"Total submissions: {len(submissions)}")
            else:
                st.warning("No assignment submissions found.")
    
        if not can_manage:
            st.info(
                "You do not have permission to modify assignment submissions. "
                "Only Admin and Course Directors can create or edit submissions."
            )
            return



    with st.expander("Update Submission", expanded=True):
        with db.get_session() as session:
            submission_service = AssignmentSubmissionService(session)
            assignment_service = AssignmentService(session)
            student_service = StudentService(session)

            try:
                submissions = submission_service.list_assignmentsubmission(
                    role_name
                )
            except PermissionError as e:
                st.error(str(e))
                submissions = []

            if not submissions:
                st.info("No submissions to update.")
            else:
                assignments = assignment_service.list_assignment(role_name)
                students = student_service.get_all_students()

                ass_ids = [a.Assignment_ID for a in assignments]
                ass_labels = {
                    a.Assignment_ID: f"{a.Assignment_ID} - {a.Name}"
                    for a in assignments
                }

                stu_ids = [s.Student_ID for s in students]
                stu_labels = {
                    s.Student_ID: f"{s.Student_ID} - {s.First_Name} {s.Last_Name}"
                    for s in students
                }

                sub_map = {
                    sub.AssignmentSubmission_ID: sub for sub in submissions
                }

                selected_sub_id = st.selectbox(
                    "Select submission to update",
                    options=list(sub_map.keys()),
                    format_func=lambda sid: f"{sid} "
                    f"(Ass {sub_map[sid].Assignment_ID}, Stu {sub_map[sid].Student_ID})",
                )

                selected_sub = sub_map[selected_sub_id]

                with st.form("update_submission_form"):
                    new_ass_id = st.selectbox(
                        "Assignment",
                        options=ass_ids,
                        index=ass_ids.index(selected_sub.Assignment_ID)
                        if selected_sub.Assignment_ID in ass_ids
                        else 0,
                        format_func=lambda aid: ass_labels.get(aid, str(aid)),
                    )
                    new_student_id = st.selectbox(
                        "Student",
                        options=stu_ids,
                        index=stu_ids.index(selected_sub.Student_ID)
                        if selected_sub.Student_ID in stu_ids
                        else 0,
                        format_func=lambda sid: stu_labels.get(sid, str(sid)),
                    )

                    old_dt = selected_sub.SubmittedTime
                    new_date = st.date_input(
                        "Submitted date", value=old_dt.date()
                    )
                    new_time = st.time_input(
                        "Submitted time", value=old_dt.time()
                    )

                    new_grade = st.number_input(
                        "Grade percentage",
                        min_value=0.1,
                        max_value=99.9,
                        value=float(selected_sub.GradePercentage),
                        step=0.1,
                    )

                    submitted_update = st.form_submit_button("Update")

                if submitted_update:
                    new_dt = datetime.combine(new_date, new_time)
                    with db.get_session() as session:
                        submission_service = AssignmentSubmissionService(session)
                        try:
                            submission_service.update_assignmentsubmission(
                                role_name,
                                selected_sub_id,
                                new_ass_id,
                                new_student_id,
                                new_dt,
                                new_grade,
                            )
                            session.commit()
                        except (
                            PermissionError,
                            ValueError,
                            LookupError,
                        ) as e:
                            st.error(f"Error updating submission: {e}")
                        else:
                            st.success("Submission updated successfully.")
                            st.rerun()

    with st.expander("Delete Submission", expanded=True):
        with db.get_session() as session:
            submission_service = AssignmentSubmissionService(session)

            try:
                submissions = submission_service.list_assignmentsubmission(
                    role_name
                )
            except PermissionError as e:
                st.error(str(e))
                submissions = []

            if not submissions:
                st.info("No submissions to delete.")
            else:
                sub_map = {
                    sub.AssignmentSubmission_ID: sub for sub in submissions
                }

                labels = {}
                for sid, sub in sub_map.items():
                    labels[sid] = (
                        f"{sid} (Ass {sub.Assignment_ID}, Stu {sub.Student_ID})"
                    )

                selected_sub_id = st.selectbox(
                    "Select submission to delete",
                    options=list(sub_map.keys()),
                    format_func=lambda sid: labels[sid],
                )

                if st.button("Confirm Delete", type="primary"):
                    with db.get_session() as session:
                        submission_service = AssignmentSubmissionService(session)
                        try:
                            submission_service.delete_assignmentsubmission(
                                role_name, selected_sub_id
                            )
                            session.commit()
                        except (
                            PermissionError,
                            ValueError,
                            LookupError,
                        ) as e:
                            st.error(f"Error deleting submission: {e}")
                        else:
                            st.success("Submission deleted successfully.")
                            st.rerun()