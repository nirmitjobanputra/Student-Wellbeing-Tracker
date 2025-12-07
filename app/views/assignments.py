import streamlit as st
import pandas as pd
from datetime import datetime, time
from typing import Optional

from app.db.database import Database
from app.services.assignment_service import AssignmentService
from app.services.module_service import ModuleService
from app.services.user_service import UserService


ALLOWED_ROLES = ["Admin", "AI Course Director", "Engineering Course Director"]


def render(db: Database, current_user_id: Optional[int] = None):
    st.subheader("Assignments")
    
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
        
    with st.expander("Add New Assignment", expanded=True):
        with db.get_session() as session:
            module_service = ModuleService(session)
            modules = module_service.list_module()
            module_ids = [m.Module_ID for m in modules]
            module_labels = {
                m.Module_ID: f"{m.Module_ID} - {m.Name}" for m in modules
            }

        with st.form("create_assignment_form"):
            selected_module_id = st.selectbox(
                "Module",
                options=module_ids,
                format_func=lambda mid: module_labels.get(mid, str(mid)),
            )
            name = st.text_input("Assignment Name")
            deadline_date = st.date_input("Deadline (date)")
            deadline_time = st.time_input("Deadline (time)", time(23, 59))
            submitted_create = st.form_submit_button("Create")

        if submitted_create:
            deadline = datetime.combine(deadline_date, deadline_time)
            with db.get_session() as session:
                assignment_service = AssignmentService(session)
                try:
                    new_id = assignment_service.create_assignment(
                        role_name, selected_module_id, name, deadline
                    )
                    session.commit()
                except (PermissionError, ValueError) as e:
                    st.error(f"Error creating assignment: {e}")
                else:
                    st.success(
                        f"Assignment created successfully (ID={new_id})."
                    )
                    st.rerun()
  
    with st.expander("List Assignment", expanded=True):
        with db.get_session() as session:
            assignment_service = AssignmentService(session)
            module_service = ModuleService(session)
    
            try:
                assignments = assignment_service.list_assignment(role_name)
            except PermissionError as e:
                st.error(str(e))
                assignments = []
    
            if assignments:
                modules = module_service.list_module()
                module_name_by_id = {m.Module_ID: m.Name for m in modules}
    
                rows = []
                for a in assignments:
                    rows.append(
                        {
                            "Assignment_ID": a.Assignment_ID,
                            "Module_ID": a.Module_ID,
                            "Module": module_name_by_id.get(
                                a.Module_ID, f"Module {a.Module_ID}"
                            ),
                            "Name": a.Name,
                            "Deadline": a.Deadline.strftime("%Y-%m-%d %H:%M")
                            if a.Deadline
                            else "",
                        }
                    )
    
                df = pd.DataFrame(rows)
                st.dataframe(df, hide_index=True, use_container_width=True)
                st.info(f"Total assignments: {len(assignments)}")
            else:
                st.warning("No assignments found.")
    
    with st.expander("Update Assignment", expanded=True):
        with db.get_session() as session:
            assignment_service = AssignmentService(session)
            module_service = ModuleService(session)
    
            try:
                assignments = assignment_service.list_assignment(role_name)
            except PermissionError as e:
                st.error(str(e))
                assignments = []
    
            if not assignments:
                st.info("No assignments to update.")
            else:
                modules = module_service.list_module()
                module_ids = [m.Module_ID for m in modules]
                module_labels = {
                    m.Module_ID: f"{m.Module_ID} - {m.Name}" for m in modules
                }
    
                ass_map = {a.Assignment_ID: a for a in assignments}
    
                selected_ass_id = st.selectbox(
                    "Select assignment to update",
                    options=list(ass_map.keys()),
                    format_func=lambda aid: f"{aid} - {ass_map[aid].Name}",
                )
    
                selected_ass = ass_map[selected_ass_id]
    
                with st.form("update_assignment_form"):
                    new_module_id = st.selectbox(
                        "Module",
                        options=module_ids,
                        index=module_ids.index(selected_ass.Module_ID)
                        if selected_ass.Module_ID in module_ids
                        else 0,
                        format_func=lambda mid: module_labels.get(mid, str(mid)),
                    )
                    new_name = st.text_input(
                        "Assignment Name", value=selected_ass.Name
                    )
    
                    old_deadline = selected_ass.Deadline
                    new_deadline_date = st.date_input(
                        "Deadline (date)", value=old_deadline.date()
                    )
                    new_deadline_time = st.time_input(
                        "Deadline (time)", value=old_deadline.time()
                    )
    
                    submitted_update = st.form_submit_button("Update")
    
                if submitted_update:
                    new_deadline = datetime.combine(
                        new_deadline_date, new_deadline_time
                    )
                    with db.get_session() as session:
                        assignment_service = AssignmentService(session)
                        try:
                            assignment_service.update_assignment(
                                role_name,
                                selected_ass_id,
                                new_module_id,
                                new_name,
                                new_deadline,
                            )
                            session.commit()
                        except (
                            PermissionError,
                            ValueError,
                            LookupError,
                        ) as e:
                            st.error(f"Error updating assignment: {e}")
                        else:
                            st.success("Assignment updated successfully.")
                            st.rerun()
    
    with st.expander("Delete Assignment", expanded=True):
        with db.get_session() as session:
            assignment_service = AssignmentService(session)
    
            try:
                assignments = assignment_service.list_assignment(role_name)
            except PermissionError as e:
                st.error(str(e))
                assignments = []
    
            if not assignments:
                st.info("No assignments to delete.")
            else:
                ass_map = {a.Assignment_ID: a for a in assignments}
    
                selected_ass_id = st.selectbox(
                    "Select assignment to delete",
                    options=list(ass_map.keys()),
                    format_func=lambda aid: f"{aid} - {ass_map[aid].Name}",
                )
    
                if st.button("Confirm Delete", type="primary"):
                    with db.get_session() as session:
                        assignment_service = AssignmentService(session)
                        try:
                            assignment_service.delete_assignment(
                                role_name, selected_ass_id
                            )
                            session.commit()
                        except (
                            PermissionError,
                            ValueError,
                            LookupError,
                        ) as e:
                            st.error(f"Error deleting assignment: {e}")
                        else:
                            st.success("Assignment deleted successfully.")
                            st.rerun()