"""
Courses View - Display course information and enrolled students.
This view allows users to:
- Select a course from a dropdown list
- View all students enrolled in the selected course
- Click on a student to navigate to their detailed profile
- Visualize the relationship between attendance and average grades for that student

  Using a bar chart grouped by attendance percentile (0-10%, 10-20%, etc.) this view is ine
  essence at a student view what was the attendance percentile for a given period and how the 
  grades relate.
  
All business logic (attendance calculation, grade averaging, binning) is handled
by StudentAnalyticsService.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from app.db.database import Database
from app.models.models import Course, StudentCourse, Student, Attendance, AssignmentSubmission, Assignment
from app.services.student_analytics_service import StudentAnalyticsService


def render(db: Database):
    """Render the Courses view."""
    st.subheader("Courses")

    # Load courses from database
    with db.get_session() as session:
        courses = session.query(Course).all()

        if not courses:
            st.warning("No courses found in the database.")
            return

        # Create dropdown for course selection
        course_options = {c.Name: c.Course_ID for c in courses}
        selected_course_name = st.selectbox(
            "Select a Course",
            options=list(course_options.keys()),
            placeholder="Choose a course..."
        )

        if selected_course_name:
            selected_course_id = course_options[selected_course_name]

            # Get students enrolled in the selected course using JOIN
            student_courses = (
                session.query(StudentCourse, Student)
                .join(Student, StudentCourse.Student_ID == Student.Student_ID)
                .filter(StudentCourse.Course_ID == selected_course_id)
                .all()
            )

            st.subheader(f"Students in {selected_course_name}")

            if student_courses:
                # Build dataframe with student IDs for reference
                students_data = pd.DataFrame([
                    {
                        'ID': student.Student_ID,
                        'First Name': student.First_Name,
                        'Last Name': student.Last_Name,
                        'Enrolled': sc.TimeStampUTC_Create
                    }
                    for sc, student in student_courses
                ])

                # Display table with row selection
                event = st.dataframe(
                    students_data,
                    width="stretch",
                    hide_index=True,
                    on_select="rerun",
                    selection_mode="single-row"
                )

                # Handle row selection
                if event.selection and event.selection.rows:
                    selected_row = event.selection.rows[0]
                    selected_student_id = int(
                        students_data.iloc[selected_row]['ID'])
                    st.session_state.page = "Student"
                    st.session_state.student_id = selected_student_id
                    st.rerun()

                st.info(f"Total students enrolled: {len(student_courses)}")

                # Attendance vs Grade Chart
                st.divider()
                st.subheader("Attendance vs Average Grade")

                # Get course details for sessions calculation
                course = session.query(Course).filter(
                    Course.Course_ID == selected_course_id).first()
                total_sessions = StudentAnalyticsService.calculate_total_sessions(
                    course.Weeks, course.SessionsPerWeek)

                # Get assignments for this course
                course_assignments = session.query(Assignment).filter(
                    Assignment.Course_ID == selected_course_id
                ).all()
                assignment_ids = [a.Assignment_ID for a in course_assignments]

                # Calculate attendance percentage and average grade for each student
                chart_data = []
                for sc, student in student_courses:
                    student_id = student.Student_ID

                    # Calculate attendance percentage using service
                    attendance_records = session.query(Attendance).filter(
                        Attendance.Course_ID == selected_course_id,
                        Attendance.Student_ID == student_id
                    ).all()

                    total_attended = sum(
                        a.SessionsAttended for a in attendance_records)
                    attendance_pct = StudentAnalyticsService.calculate_attendance_percentage(
                        total_attended, total_sessions)

                    # Calculate average grade using service
                    if assignment_ids:
                        submissions = session.query(AssignmentSubmission).filter(
                            AssignmentSubmission.Student_ID == student_id,
                            AssignmentSubmission.Assignment_ID.in_(
                                assignment_ids)
                        ).all()

                        grades = [s.GradePercentage for s in submissions]
                        avg_grade = StudentAnalyticsService.calculate_average_grade(
                            grades)
                    else:
                        avg_grade = None

                    if avg_grade is not None:
                        chart_data.append({
                            'Student': f"{student.First_Name} {student.Last_Name}",
                            'Attendance %': attendance_pct,
                            'Average Grade': avg_grade
                        })

                if chart_data:
                    chart_df = pd.DataFrame(chart_data)

                    # Use service to create attendance percentile bins
                    chart_df['Attendance Percentile'] = chart_df['Attendance %'].apply(
                        StudentAnalyticsService.get_attendance_percentile_bin
                    )

                    # Group by percentile and calculate mean grade
                    grouped = chart_df.groupby('Attendance Percentile', observed=False)[
                        'Average Grade'].mean().reset_index()

                    # Ensure all bins are present with 0 for missing values
                    grouped['Average Grade'] = grouped['Average Grade'].fillna(
                        0)

                    fig = px.bar(
                        grouped,
                        x='Attendance Percentile',
                        y='Average Grade',
                        title='Average Grade by Attendance Percentile',
                        labels={
                            'Average Grade': 'Average Grade (%)', 'Attendance Percentile': 'Attendance Percentile'}
                    )
                    fig.update_layout(xaxis_tickangle=-45)
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No grade data available for this course.")
            else:
                st.warning(
                    f"No students are registered in {selected_course_name}.")