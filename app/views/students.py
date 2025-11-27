"""
Students List View - Manage and view all students in the system.

This view provides comprehensive student management functionality:
- Display a searchable, sortable table of all students with their basic information
- Add new students via an expandable form
- Enroll new students in multiple courses during creation
- Click on any student row to navigate to their detailed profile page

The view serves as the main entry point for student management and provides
quick access to individual student records through interactive table selection.
CRUD operations are performed directly on the database with appropriate feedback
to the user.
"""

import streamlit as st
import pandas as pd
from app.db.database import Database
from app.models.models import Student, Course, StudentCourse


def render(db: Database):
    st.subheader("Students List")

    # Add new student form
    with st.expander("Add New Student"):
        with st.form("add_student_form"):
            col1, col2 = st.columns(2)
            with col1:
                first_name = st.text_input("First Name")
            with col2:
                last_name = st.text_input("Last Name")

            # Load courses for selection
            with db.get_session() as session:
                courses = session.query(Course).all()
                course_options = {c.Name: c.Course_ID for c in courses}

            selected_courses = st.multiselect(
                "Enroll in Courses",
                options=list(course_options.keys()),
                help="Select one or more courses to enroll the student in"
            )

            submitted = st.form_submit_button("Add Student")

            if submitted:
                if first_name and last_name:
                    with db.get_session() as session:
                        new_student = Student(
                            First_Name=first_name,
                            Last_Name=last_name
                        )
                        session.add(new_student)
                        session.flush()  # Get the student ID

                        # Enroll student in selected courses
                        for course_name in selected_courses:
                            course_id = course_options[course_name]
                            student_course = StudentCourse(
                                Student_ID=new_student.Student_ID,
                                Course_ID=course_id
                            )
                            session.add(student_course)

                    st.success(
                        f"Student '{first_name} {last_name}' added successfully!")
                    if selected_courses:
                        st.success(
                            f"Enrolled in: {', '.join(selected_courses)}")
                    st.rerun()
                else:
                    st.error("Please fill in both first name and last name.")

    # Load students from database
    with db.get_session() as session:
        students_list = session.query(Student).all()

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