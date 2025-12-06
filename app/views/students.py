"""
Students List View - Manages and view all students in the system.

This view provides a student management functionality:
- Displays a searchable, sortable table of all students with their basic information
- Add new students via a form
- Enrolls new students in multiple courses during creation
- Click on any student row to navigate to their detailed profile page view will depend
on permissions.

The view acts as the main entry point for student management and provides
quick access to individual student records through the nice looking table.
CRUD operations use the repository for separation ie no direct access from students.py.
"""

import streamlit as st
import pandas as pd
from typing import Optional
from app.db.database import Database
from app.services.students_service import StudentService
from app.services.course_service import CourseService
from app.services.studentcourse_service import StudentCourseService
from app.services.authorization_service import AuthorizationService
from app.services.user_service import UserService


def render(db: Database, current_user_id: Optional[int] = None):
    st.subheader("Students List")

    # Initialize authorization service and get permissions
    with db.get_session() as session:
        # Fetch user within this session to avoid detached instance error
        current_user = None
        if current_user_id is not None:
            user_service = UserService(session)
            try:
                current_user = user_service.read_user(current_user_id)
            except LookupError:
                current_user = None

        auth_service = AuthorizationService(session)
        can_create = auth_service.can_create_student(current_user)

    # Add new student form - only show if user has permission
    if can_create:
        with st.expander("Add New Student", expanded=True):
            with st.form("add_student_form"):
                col1, col2 = st.columns(2)
                with col1:
                    first_name = st.text_input("First Name")
                with col2:
                    last_name = st.text_input("Last Name")

                # Load courses for selection using service
                with db.get_session() as session:
                    course_service = CourseService(session)
                    courses = course_service.list_course()
                    course_options = {c.Name: c.Course_ID for c in courses}

                selected_courses = st.multiselect(
                    "Enroll in Courses",
                    options=list(course_options.keys()),
                    help="Select one or more courses to enroll the student in"
                )

                submitted = st.form_submit_button("Add Student")

                if submitted:
                    # Re-check authorization before creating
                    with db.get_session() as session:
                        # Fetch user within this session
                        current_user = None
                        if current_user_id is not None:
                            user_service = UserService(session)
                            try:
                                current_user = user_service.read_user(
                                    current_user_id)
                            except LookupError:
                                current_user = None

                        auth_service = AuthorizationService(session)
                        if not auth_service.can_create_student(current_user):
                            st.error(
                                "You do not have permission to create students.")
                        elif first_name and last_name:
                            student_service = StudentService(session)
                            student_course_service = StudentCourseService(
                                session)

                            # Create and add new student using service
                            try:
                                new_student_id = student_service.create_student(
                                    first_name, last_name
                                )

                                # Enroll student in selected courses using service
                                for course_name in selected_courses:
                                    course_id = course_options[course_name]
                                    student_course_service.create_studentcourse(
                                        Course_ID=course_id,
                                        Student_ID=new_student_id
                                    )

                                session.commit()

                                st.success(
                                    f"Student '{first_name} {last_name}' added successfully!")
                                if selected_courses:
                                    st.success(
                                        f"Enrolled in: {', '.join(selected_courses)}")
                                st.rerun()
                            except ValueError as e:
                                st.error(f"Error creating student: {e}")
                        else:
                            st.error(
                                "Please fill in both first name and last name.")

    # Load students from database - filtered by authorization
    with st.expander("List Student", expanded=True):
        with db.get_session() as session:
            # Fetch user within this session
            current_user = None
            if current_user_id is not None:
                user_service = UserService(session)
                try:
                    current_user = user_service.read_user(current_user_id)
                except LookupError:
                    current_user = None
    
            auth_service = AuthorizationService(session)
            accessible_student_ids = auth_service.get_accessible_students(
                current_user)
    
            student_service = StudentService(session)
            all_students = student_service.get_all_students()
    
            # Filter to only accessible students
            students_list = [
                s for s in all_students
                if s.Student_ID in accessible_student_ids
            ]
    
            if students_list:
                # Build dataframe with student IDs for reference
                students_data = pd.DataFrame([
                    {
                        'ID': s.Student_ID,
                        'First Name': s.First_Name,
                        'Last Name': s.Last_Name,
                    }
                    for s in students_list
                ])
    
                # Displays table with row selection
                event = st.dataframe(
                    students_data,
                    width="stretch",
                    hide_index=True,
                    on_select="rerun",
                    selection_mode="single-row"
                )
    
                # Handles row selection
                if event.selection and event.selection.rows:
                    selected_row = event.selection.rows[0]
                    selected_student_id = int(
                        students_data.iloc[selected_row]['ID'])
                    st.session_state.page = "Student"
                    st.session_state.student_id = selected_student_id
                    st.rerun()
    
                st.info(f"Total students: {len(students_list)}")
            else:
                st.warning("No students found in the database.")


    #Below are the Update and Delete function by the Admin only, other role are not allowed 
    with st.expander("Update Student Information", expanded=True):
        with db.get_session() as session:
            student_service = StudentService(session)
            user_service = UserService(session)
            auth_service = AuthorizationService(session)
            
            current_user = None
            current_role_name = None
            if current_user_id is not None:
                try:
                    current_user = user_service.read_user(current_user_id)
                    current_role_name = current_user.role.Name  
                except LookupError:
                    current_user = None
    
            if current_role_name != "Admin":
                st.warning("Only Admin can delete students.")
            else:
                all_students = student_service.get_all_students()
                
            accessible_ids = auth_service.get_accessible_students(current_user)
            editable_students = [s for s in all_students if s.Student_ID in accessible_ids]
    
            if not editable_students:
                st.info("You do not have permission to update any students.")
            else:
                student_map = {
                    s.Student_ID: f"{s.Student_ID} - {s.First_Name} {s.Last_Name}"
                    for s in editable_students
                }
    
                selected_id = st.selectbox(
                    "Select a student to update",
                    options=list(student_map.keys()),
                    format_func=lambda sid: student_map[sid],
                )
    
                selected_student = student_service.read_student(selected_id)
    
                with st.form("update_student_form"):
                    new_first = st.text_input(
                        "First Name",
                        value=selected_student.First_Name
                    )
                    new_last = st.text_input(
                        "Last Name",
                        value=selected_student.Last_Name
                    )
                    submitted = st.form_submit_button("Update")
    
                if submitted:
                    with db.get_session() as update_session:
                        update_service = StudentService(update_session)
                        try:
                            update_service.update_student(selected_id, new_first, new_last)
                            update_session.commit()
                            st.success("Student updated successfully!")
                            st.rerun()
                        except ValueError as e:
                            st.error(f"Invalid input: {e}")
                        except LookupError as e:
                            st.error(str(e))



