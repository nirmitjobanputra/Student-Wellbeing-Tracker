"""
Student Detail Views show omprehensive information about an individual student.

This view provides a detailed profile for a selected student, including:
- Basic student information
- List of courses the student is enrolled in
- Wellbeing survey responses displayed in a tabular format
- Attendance records across all enrolled courses
- More views will be added with each commit

The view is accessed by selecting a student from the Courses view or other
navigation points in the application to be added. What can be viewed depends on user access
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from typing import Optional
from app.db.database import Database
from app.models.models import Student, StudentCourse, Survey, Attendance, AssignmentSubmission, Assignment, Course, Module, User
from app.services.student_analytics_service import StudentAnalyticsService
from app.auth.authorization_service import AuthorizationService


def render(db: Database, student_id: int, current_user_id: Optional[int] = None):
    """Render the Student detail view."""

    with db.get_session() as session:
        # Fetch user within this session to avoid detached instance error
        current_user = None
        if current_user_id is not None:
            current_user = session.query(User).filter(
                User.User_ID == current_user_id
            ).first()

        # Authorization check - verify user can access this student
        auth_service = AuthorizationService(session)
        if not auth_service.can_access_student(current_user, student_id):
            st.error(
                "You do not have permission to view this student's information.")
            return

        # Check if user can access wellbeing data
        can_access_wellbeing = auth_service.can_access_wellbeing_data(
            current_user, student_id)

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

        # Enrolled courses and their modules
        st.subheader("Enrolled Modules")
        student_courses = (
            session.query(StudentCourse, Course)
            .join(Course, StudentCourse.Course_ID == Course.Course_ID)
            .filter(StudentCourse.Student_ID == student_id)
            .all()
        )

        if student_courses:
            # Get modules for enrolled courses
            enrolled_course_ids = [
                course.Course_ID for sc, course in student_courses]
            modules = session.query(Module).filter(
                Module.Course_ID.in_(enrolled_course_ids)
            ).all()

            if modules:
                modules_data = pd.DataFrame([
                    {
                        'Module': module.Name,
                        'Weeks': module.Weeks,
                        'Sessions/Week': module.SessionsPerWeek
                    }
                    for module in modules
                ])
                st.dataframe(modules_data, width="stretch")
            else:
                st.info("No modules found for enrolled courses.")
        else:
            st.info("Not enrolled in any modules.")

        st.divider()

        # Surveys - only show if user has wellbeing data access
        surveys = []
        if can_access_wellbeing:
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
                        'Hours Slept': s.AvgSleepHours
                    }
                    for s in surveys
                ])
                st.dataframe(surveys_data, width="stretch")
            else:
                st.info("No survey data available.")
        else:
            st.info("You do not have permission to view wellbeing data.")

        st.divider()

        # Time-series visualizations
        st.subheader("📈 Student Trends Over Time")

        if surveys:
            # Prepare time-series data
            time_series_data = []

            # Get the earliest survey date to calculate week numbers
            earliest_date = min(s.Date for s in surveys)

            # Track cumulative grade for carrying forward
            last_grade = None

            for survey in surveys:
                week_date = survey.Date
                # Calculate week number based on days since earliest survey (1-indexed)
                days_diff = (week_date - earliest_date).days
                week_num = (days_diff // 7) + 1

                # Get attendance for THIS SPECIFIC WEEK across all courses
                weekly_attendance = session.query(Attendance).filter(
                    Attendance.Student_ID == student_id,
                    Attendance.Week == week_num
                ).all()

                # Calculate sessions attended this week
                sessions_attended_this_week = sum(
                    a.SessionsAttended for a in weekly_attendance)

                # Calculate sessions scheduled this week across enrolled modules using JOIN
                enrolled_courses = session.query(StudentCourse).filter(
                    StudentCourse.Student_ID == student_id
                ).all()
                enrolled_course_ids = [sc.Course_ID for sc in enrolled_courses]

                enrolled_modules = session.query(Module).filter(
                    Module.Course_ID.in_(enrolled_course_ids)
                ).all()

                sessions_scheduled_this_week = 0
                for module in enrolled_modules:
                    # Only count sessions if the module is active in this week
                    if week_num <= module.Weeks:
                        sessions_scheduled_this_week += module.SessionsPerWeek

                # Calculate weekly attendance percentage using service
                attendance_pct = StudentAnalyticsService.calculate_weekly_attendance_percentage(
                    sessions_attended_this_week, sessions_scheduled_this_week
                )

                # Get grades submitted UP TO this week (cumulative average)
                # Calculate end of current week
                week_end = earliest_date + pd.Timedelta(days=(week_num * 7))

                submissions_up_to_week = session.query(AssignmentSubmission).filter(
                    AssignmentSubmission.Student_ID == student_id,
                    AssignmentSubmission.SubmittedTime <= week_end
                ).all()

                grades = [s.GradePercentage for s in submissions_up_to_week]
                avg_grade = StudentAnalyticsService.calculate_cumulative_average_grade(
                    grades)

                # Carry forward last grade if no new submissions
                if avg_grade is not None:
                    last_grade = avg_grade
                else:
                    avg_grade = last_grade

                time_series_data.append({
                    'Date': week_date,
                    'Attendance %': attendance_pct,
                    'Average Grade': avg_grade,
                    'Stress Level': survey.StressLevel if survey.StressLevel else 0,
                    'Sleep Hours': survey.AvgSleepHours if survey.AvgSleepHours else 0
                })

            ts_df = pd.DataFrame(time_series_data)
            ts_df = ts_df.sort_values('Date')

            # Chart 1: Attendance over time
            col1, col2 = st.columns(2)

            with col1:
                # Split data into weeks with scheduled sessions vs weeks without
                df_with_sessions = ts_df[ts_df['Attendance %'].notna()].copy()
                df_no_sessions = ts_df[ts_df['Attendance %'].isna()].copy()

                fig1 = px.line(
                    df_with_sessions,
                    x='Date',
                    y='Attendance %',
                    title='Attendance % Over Time',
                    markers=True
                )

                # Add green markers for weeks with no scheduled sessions
                if not df_no_sessions.empty:
                    fig1.add_scatter(
                        x=df_no_sessions['Date'],
                        y=[100] * len(df_no_sessions),  # Place at top
                        mode='markers',
                        marker=dict(color='green', size=8, symbol='circle'),
                        name='No sessions scheduled',
                        showlegend=True
                    )

                st.plotly_chart(fig1, use_container_width=True)

            with col2:
                # Chart 2: Grades over time (only show weeks with grades)
                df_with_grades = ts_df[ts_df['Average Grade'].notna()].copy()

                fig2 = px.line(
                    df_with_grades,
                    x='Date',
                    y='Average Grade',
                    title='Average Grade Over Time',
                    markers=True
                )
                st.plotly_chart(fig2, use_container_width=True)

            # Chart 3: Stress over time
            col3, col4 = st.columns(2)

            with col3:
                fig3 = px.line(
                    ts_df,
                    x='Date',
                    y='Stress Level',
                    title='Stress Level Over Time',
                    markers=True
                )
                st.plotly_chart(fig3, use_container_width=True)

            with col4:
                # Chart 4: Sleep over time
                fig4 = px.line(
                    ts_df,
                    x='Date',
                    y='Sleep Hours',
                    title='Sleep Hours Over Time',
                    markers=True
                )
                st.plotly_chart(fig4, use_container_width=True)
        else:
            st.info("No time-series data available - need survey data.")
