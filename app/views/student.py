"""
Student Detail View - Display comprehensive information about an individual student.

This view provides a detailed profile for a selected student, including:
- Basic student information (ID, UID, name, timestamps)
- List of courses the student is enrolled in
- Wellbeing survey responses displayed in a tabular format
- Attendance records across all enrolled courses

The view is accessed by selecting a student from the Courses view or other
navigation points in the application. All student data is queried from the
database and presented in an organized, readable format.
"""

import streamlit as st
import pandas as pd
from app.db.database import Database
from app.models.models import Student, StudentCourse, Survey, Attendance


def render(db: Database, student_id: int):
    """Render the Student detail view."""

    with db.get_session() as session:
        student = session.query(Student).filter(
            Student.Student_ID == student_id).first()

        if not student:
            st.error("Student not found.")
            return

        # Student header
        st.subheader(f"{student.First_Name} {student.Last_Name}")

        # Student details
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Student ID:** {student.Student_ID}")
            st.write(f"**UID:** {student.Student_UID}")
        with col2:
            st.write(f"**Created:** {student.TimeStampUTC_Create}")
            st.write(f"**Last Updated:** {student.TimeStampUTC_Amend}")

        st.divider()

        # Enrolled courses
        st.subheader("Enrolled Courses")
        student_courses = (
            session.query(StudentCourse)
            .filter(StudentCourse.Student_ID == student_id)
            .all()
        )

        if student_courses:
            courses_data = pd.DataFrame([
                {
                    'Course': sc.course.Name,
                    'Weeks': sc.course.Weeks,
                    'Sessions/Week': sc.course.SessionsPerWeek,
                    'Enrolled': sc.TimeStampUTC_Create
                }
                for sc in student_courses
            ])
            st.dataframe(courses_data, width="stretch")
        else:
            st.info("Not enrolled in any courses.")

        st.divider()

        # Surveys
        st.subheader("Wellbeing Surveys")
        surveys = (
            session.query(Survey)
            .filter(Survey.Student_ID == student_id)
            .order_by(Survey.Date.desc())
            .all()
        )

        if surveys:
            surveys_data = pd.DataFrame([
                {
                    'Date': s.Date,
                    'Stress Level': s.StressLevel,
                    'Avg Sleep Hours': s.AvgSleepHours
                }
                for s in surveys
            ])
            st.dataframe(surveys_data, width="stretch")
        else:
            st.info("No survey data available.")