import streamlit as st
import pandas as pd
from typing import Optional

from app.db.database import Database
from app.services.attendance_service import AttendanceService
from app.services.module_service import ModuleService
from app.services.students_service import StudentService
from app.services.user_service import UserService


ALLOWED_ROLES = ["Admin", "AI Course Director", "Engineering Course Director"]


def render(db: Database, current_user_id: Optional[int] = None):
    st.subheader("Attendance Records")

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

        can_manage = role_name in ALLOWED_ROLES

    with st.expander("Add New Attendance", expanded=True):
        with db.get_session() as session:
            attendance_service = AttendanceService(session)
            module_service = ModuleService(session)
            student_service = StudentService(session)

            modules = module_service.list_module()
            students = student_service.get_all_students()

            module_ids = [m.Module_ID for m in modules]
            module_labels = {m.Module_ID: f"{m.Module_ID} - {m.Name}" for m in modules}

            student_ids = [s.Student_ID for s in students]
            student_labels = {
                s.Student_ID: f"{s.Student_ID} - {s.First_Name} {s.Last_Name}"
                for s in students
            }

        if not can_manage:
            st.info("Only Admin and Course Directors can create attendance records.")
        else:
            with st.form("create_attendance_form"):
                selected_module_id = st.selectbox(
                    "Module",
                    options=module_ids,
                    format_func=lambda mid: module_labels.get(mid, str(mid)),
                )
                selected_student_id = st.selectbox(
                    "Student",
                    options=student_ids,
                    format_func=lambda sid: student_labels.get(sid, str(sid)),
                )
                week = st.number_input(
                    "Teaching Week (1–12)", min_value=1, max_value=12, value=1, step=1
                )
                sessions_attended = st.number_input(
                    "Sessions Attended (0–3)", min_value=0, max_value=3, value=0, step=1
                )

                submitted_create = st.form_submit_button("Create")

            if submitted_create:
                with db.get_session() as session:
                    attendance_service = AttendanceService(session)
                    try:
                        new_id = attendance_service.create_attendance(
                            selected_module_id,
                            selected_student_id,
                            int(week),
                            int(sessions_attended),
                        )
                        session.commit()
                    except ValueError as e:
                        st.error(f"Error creating attendance: {e}")
                    else:
                        st.success(f"Attendance created successfully (ID={new_id}).")
                        st.rerun()

    with st.expander("List Attendance", expanded=True):
        with db.get_session() as session:
            attendance_service = AttendanceService(session)
            module_service = ModuleService(session)
            student_service = StudentService(session)

            records = attendance_service.list_attendance()

            if records:
                modules = module_service.list_module()
                students = student_service.get_all_students()

                module_name_by_id = {m.Module_ID: m.Name for m in modules}
                student_name_by_id = {
                    s.Student_ID: f"{s.First_Name} {s.Last_Name}" for s in students
                }

                rows = []
                for att in records:
                    rows.append(
                        {
                            "Attendance_ID": att.Attendance_ID,
                            "Module": module_name_by_id.get(
                                att.Module_ID, f"Module {att.Module_ID}"
                            ),
                            "Student": student_name_by_id.get(
                                att.Student_ID, f"Student {att.Student_ID}"
                            ),
                            "Week": att.Week,
                            "Sessions Attended": att.SessionsAttended,
                        }
                    )

                df = pd.DataFrame(rows)
                st.dataframe(df, hide_index=True, use_container_width=True)
                st.info(f"Total attendance records: {len(records)}")
            else:
                st.warning("No attendance records found.")

    if not can_manage:
        st.info(
            "You do not have permission to modify attendance records. "
            "Only Admin and Course Directors can update or delete."
        )
        return

    with st.expander("Update Attendance", expanded=True):
        with db.get_session() as session:
            attendance_service = AttendanceService(session)
            module_service = ModuleService(session)
            student_service = StudentService(session)

            records = attendance_service.list_attendance()

            if not records:
                st.info("No attendance records to update.")
            else:
                modules = module_service.list_module()
                students = student_service.get_all_students()

                module_ids = [m.Module_ID for m in modules]
                module_labels = {m.Module_ID: f"{m.Module_ID} - {m.Name}" for m in modules}

                student_ids = [s.Student_ID for s in students]
                student_labels = {
                    s.Student_ID: f"{s.Student_ID} - {s.First_Name} {s.Last_Name}"
                    for s in students
                }

                att_map = {att.Attendance_ID: att for att in records}

                selected_att_id = st.selectbox(
                    "Select attendance record to update",
                    options=list(att_map.keys()),
                    format_func=lambda aid: f"{aid} "
                    f"(Module {att_map[aid].Module_ID}, Student {att_map[aid].Student_ID}, Week {att_map[aid].Week})",
                )

                selected_att = att_map[selected_att_id]

                with st.form("update_attendance_form"):
                    new_module_id = st.selectbox(
                        "Module",
                        options=module_ids,
                        index=module_ids.index(selected_att.Module_ID)
                        if selected_att.Module_ID in module_ids
                        else 0,
                        format_func=lambda mid: module_labels.get(mid, str(mid)),
                    )
                    new_student_id = st.selectbox(
                        "Student",
                        options=student_ids,
                        index=student_ids.index(selected_att.Student_ID)
                        if selected_att.Student_ID in student_ids
                        else 0,
                        format_func=lambda sid: student_labels.get(sid, str(sid)),
                    )
                    new_week = st.number_input(
                        "Teaching Week (1–12)",
                        min_value=1,
                        max_value=12,
                        value=int(selected_att.Week),
                        step=1,
                    )
                    new_sessions_attended = st.number_input(
                        "Sessions Attended (0–3)",
                        min_value=0,
                        max_value=3,
                        value=int(selected_att.SessionsAttended),
                        step=1,
                    )

                    submitted_update = st.form_submit_button("Update")

                if submitted_update:
                    with db.get_session() as session:
                        attendance_service = AttendanceService(session)
                        try:
                            attendance_service.update_attendance(
                                selected_att_id,
                                int(new_module_id),
                                int(new_student_id),
                                int(new_week),
                                int(new_sessions_attended),
                            )
                            session.commit()
                        except (ValueError, LookupError) as e:
                            st.error(f"Error updating attendance: {e}")
                        else:
                            st.success("Attendance updated successfully.")
                            st.rerun()

    with st.expander("Delete Attendance", expanded=True):
        with db.get_session() as session:
            attendance_service = AttendanceService(session)
            records = attendance_service.list_attendance()

            if not records:
                st.info("No attendance records to delete.")
            else:
                att_map = {att.Attendance_ID: att for att in records}

                labels = {
                    aid: f"{aid} (Module {att.Module_ID}, Student {att.Student_ID}, Week {att.Week})"
                    for aid, att in att_map.items()
                }

                selected_att_id = st.selectbox(
                    "Select attendance record to delete",
                    options=list(att_map.keys()),
                    format_func=lambda aid: labels[aid],
                )

                if st.button("Confirm Delete", type="primary"):
                    with db.get_session() as session:
                        attendance_service = AttendanceService(session)
                        try:
                            attendance_service.delete_attendance(selected_att_id)
                            session.commit()
                        except (ValueError, LookupError) as e:
                            st.error(f"Error deleting attendance: {e}")
                        else:
                            st.success("Attendance deleted successfully.")
                            st.rerun()