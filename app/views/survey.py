import streamlit as st
import pandas as pd
from typing import Optional

from app.db.database import Database
from app.services.survey_service import SurveyService
from app.services.students_service import StudentService
from app.services.user_service import UserService

ALLOWED_ROLES = ["Admin", "Wellbeing Officer"]


def render(db: Database, current_user_id: Optional[int] = None):
    st.subheader("Student Wellbeing Surveys")

    with db.get_session() as session:
        user_service = UserService(session)
        current_user = None
        role_name = "Guest"

        if current_user_id is not None:
            try:
                current_user = user_service.read_user(current_user_id)
                if getattr(current_user, "role", None) is not None:
                    role_name = current_user.role.Name
            except LookupError:
                current_user = None

    if role_name not in ALLOWED_ROLES:
        st.warning(
            "You do not have permission to view or manage wellbeing surveys. "
            "Only Admin and Wellbeing Officers can access this page."
        )
        return

    with st.expander("Add New Survey", expanded=True):
        with db.get_session() as session:
            survey_service = SurveyService(session)
            student_service = StudentService(session)

            students = student_service.get_all_students()
            student_ids = [s.Student_ID for s in students]
            student_labels = {
                s.Student_ID: f"{s.Student_ID} - {s.First_Name} {s.Last_Name}"
                for s in students
            }

        with st.form("create_survey_form"):
            selected_student_id = st.selectbox(
                "Student",
                options=student_ids,
                format_func=lambda sid: student_labels.get(sid, str(sid)),
            )
            stress = st.slider(
                "Stress Level (1 = low, 5 = high)", min_value=1, max_value=5, value=3
            )
            sleep = st.slider(
                "Average Sleep Hours (1–24)", min_value=1, max_value=24, value=7
            )
            submitted_create = st.form_submit_button("Create")

        if submitted_create:
            with db.get_session() as session:
                survey_service = SurveyService(session)
                try:
                    new_id = survey_service.create_survey(
                        role_name,
                        selected_student_id,
                        int(stress),
                        int(sleep),
                    )
                    session.commit()
                except (PermissionError, ValueError) as e:
                    st.error(f"Error creating survey: {e}")
                else:
                    st.success(f"Survey created successfully (ID={new_id}).")
                    st.rerun()

    with st.expander("List Surveys", expanded=True):
        with db.get_session() as session:
            survey_service = SurveyService(session)
            student_service = StudentService(session)

            try:
                surveys = survey_service.list_survey(role_name)
            except PermissionError as e:
                st.error(str(e))
                surveys = []

            if surveys:
                students = student_service.get_all_students()
                student_name_by_id = {
                    s.Student_ID: f"{s.First_Name} {s.Last_Name}"
                    for s in students
                }

                rows = []
                for sv in surveys:
                    rows.append(
                        {
                            "Survey_ID": sv.Survey_ID,
                            "Student": student_name_by_id.get(
                                sv.Student_ID, f"Student {sv.Student_ID}"
                            ),
                            "Student_ID": sv.Student_ID,
                            "Stress Level": sv.StressLevel,
                            "Avg Sleep Hours": sv.AvgSleepHours,
                            "Date": getattr(sv, "Date", None),
                        }
                    )

                df = pd.DataFrame(rows)
                st.dataframe(df, hide_index=True, use_container_width=True)
                st.info(f"Total surveys: {len(surveys)}")
            else:
                st.warning("No surveys found.")


    with st.expander("Update Survey", expanded=True):
        with db.get_session() as session:
            survey_service = SurveyService(session)

            try:
                surveys = survey_service.list_survey(role_name)
            except PermissionError as e:
                st.error(str(e))
                surveys = []

            if not surveys:
                st.info("No surveys to update.")
            else:
                sv_map = {sv.Survey_ID: sv for sv in surveys}

                selected_sv_id = st.selectbox(
                    "Select survey to update",
                    options=list(sv_map.keys()),
                    format_func=lambda sid: f"{sid} (Student {sv_map[sid].Student_ID})",
                )

                selected_sv = sv_map[selected_sv_id]

                with st.form("update_survey_form"):
                    new_stress = st.slider(
                        "Stress Level (1–5)",
                        min_value=1,
                        max_value=5,
                        value=int(selected_sv.StressLevel),
                    )
                    new_sleep = st.slider(
                        "Average Sleep Hours (1–24)",
                        min_value=1,
                        max_value=24,
                        value=int(selected_sv.AvgSleepHours),
                    )
                    submitted_update = st.form_submit_button("Update")

                if submitted_update:
                    with db.get_session() as session:
                        survey_service = SurveyService(session)
                        try:
                            survey_service.update_survey(
                                role_name,
                                selected_sv_id,
                                int(new_stress),
                                int(new_sleep),
                            )
                            session.commit()
                        except (PermissionError, ValueError, LookupError) as e:
                            st.error(f"Error updating survey: {e}")
                        else:
                            st.success("Survey updated successfully.")
                            st.rerun()

    with st.expander("Delete Survey", expanded=True):
        with db.get_session() as session:
            survey_service = SurveyService(session)

            try:
                surveys = survey_service.list_survey(role_name)
            except PermissionError as e:
                st.error(str(e))
                surveys = []

            if not surveys:
                st.info("No surveys to delete.")
            else:
                sv_map = {sv.Survey_ID: sv for sv in surveys}

                labels = {
                    sid: f"{sid} (Student {sv.Student_ID})"
                    for sid, sv in sv_map.items()
                }

                selected_sv_id = st.selectbox(
                    "Select survey to delete",
                    options=list(sv_map.keys()),
                    format_func=lambda sid: labels[sid],
                )

                if st.button("Confirm Delete", type="primary"):
                    with db.get_session() as session:
                        survey_service = SurveyService(session)
                        try:
                            survey_service.delete_survey(role_name, selected_sv_id)
                            session.commit()
                        except (PermissionError, ValueError, LookupError) as e:
                            st.error(f"Error deleting survey: {e}")
                        else:
                            st.success("Survey deleted successfully.")
                            st.rerun()