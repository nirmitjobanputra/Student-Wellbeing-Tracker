"""
Students Lisst View - Manages and view all students in the system.

This view provides a student management functionality:
- Displays a searchable, sortable table of all students with their basic information
- Add new students via a form
- Enrolls new students in multiple courses during creation
- Click on any student row to navigate to their detailed profile page veiw will depend
on permissions.

The view acts as the main entry point for student management and provides
quick access to individual student records through the nice looking table.
CRUD operations use the repository for seperation ie no direct access from students.py.
"""

import streamlit as st
import pandas as pd
from app.db.database import Database
from app.models.models import Student, Course, StudentCourse
from app.repositories.students_repo import StudentsRepo
from app.repositories.course_repo import CourseRepo
from app.repositories.studentcourse_repo import StudentCourseRepo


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
                if first_name and last_name:
                    with db.get_session() as session:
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
                    st.error("Please fill in both first name and last name.")

    # Load students from database using repository
    with db.get_session() as session:
        student_repo = StudentsRepo(session)
        students_list = student_repo.get_all()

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
