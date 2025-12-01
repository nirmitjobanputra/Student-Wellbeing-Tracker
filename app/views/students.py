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
from app.models.models import Student, Course, StudentCourse, User
from app.repositories.students_repo import StudentsRepo
from app.repositories.course_repo import CourseRepo
from app.repositories.studentcourse_repo import StudentCourseRepo
from app.auth.authorization_service import AuthorizationService


def render(db: Database, current_user_id: Optional[int] = None):
    st.subheader("Students List")

    # Initialize authorization service and get permissions
    with db.get_session() as session:
        # Fetch user within this session to avoid detached instance error
        current_user = None
        if current_user_id is not None:
            current_user = session.query(User).filter(
                User.User_ID == current_user_id
            ).first()

        auth_service = AuthorizationService(session)
        can_create = auth_service.can_create_student(current_user)

    # Add new student form - only show if user has permission
    if can_create:
        with st.expander("Add New Student"):
            with st.form("add_student_form"):
                col1, col2 = st.columns(2)
                with col1:
                    first_name = st.text_input("First Name")
                with col2:
                    last_name = st.text_input("Last Name")

                # Load courses for selection using repository
                with db.get_session() as session:
                    course_repo = CourseRepo(session)
                    courses = course_repo.get_all()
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
                            current_user = session.query(User).filter(
                                User.User_ID == current_user_id
                            ).first()

                        auth_service = AuthorizationService(session)
                        if not auth_service.can_create_student(current_user):
                            st.error(
                                "You do not have permission to create students.")
                        elif first_name and last_name:
                            student_repo = StudentsRepo(session)
                            studentcourse_repo = StudentCourseRepo(session)

                            # Create and add new student using repository
                            new_student = Student(
                                First_Name=first_name,
                                Last_Name=last_name
                            )
                            session.add(new_student)
                            session.flush()  # Get the student ID before enrollments

                            # Enroll student in selected courses using repository
                            for course_name in selected_courses:
                                course_id = course_options[course_name]
                                student_course = StudentCourse(
                                    Student_ID=new_student.Student_ID,
                                    Course_ID=course_id
                                )
                                session.add(student_course)

                            session.commit()

                            st.success(
                                f"Student '{first_name} {last_name}' added successfully!")
                            if selected_courses:
                                st.success(
                                    f"Enrolled in: {', '.join(selected_courses)}")
                            st.rerun()
                        else:
                            st.error(
                                "Please fill in both first name and last name.")

    # Load students from database - filtered by authorization
    with db.get_session() as session:
        # Fetch user within this session
        current_user = None
        if current_user_id is not None:
            current_user = session.query(User).filter(
                User.User_ID == current_user_id
            ).first()

        auth_service = AuthorizationService(session)
        accessible_student_ids = auth_service.get_accessible_students(
            current_user)

        student_repo = StudentsRepo(session)
        all_students = student_repo.get_all()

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
