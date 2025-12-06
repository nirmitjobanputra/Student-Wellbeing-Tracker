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
from app.services.student_analytics_service import StudentAnalyticsService
from app.services.authorization_service import AuthorizationService
from app.services.students_service import StudentService
from app.services.studentcourse_service import StudentCourseService
from app.services.survey_service import SurveyService
from app.services.attendance_service import AttendanceService
from app.services.assignment_service import AssignmentService
from app.services.module_service import ModuleService
from app.services.user_service import UserService


def render(db: Database, student_id: int, current_user_id: Optional[int] = None):
    """Render the Student detail view."""

    # Initialize services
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

        # Check if user has access to this student
        if not auth_service.can_access_student(current_user, student_id):
            st.error("You do not have permission to view this student.")
            if st.button("Back to List"):
                st.session_state.page = "Students"
                st.rerun()
            return

        # Check if user can access wellbeing data
        can_access_wellbeing = auth_service.can_access_wellbeing_data(
            current_user, student_id)

        # Get student details using Service
        student_service = StudentService(session)
        student = student_service.read_student(student_id)

        if not student:
            st.error("Student not found.")
            if st.button("Back to List"):
                st.session_state.page = "Students"
                st.rerun()
            return

        st.header(f"Student Profile: {student.First_Name} {student.Last_Name}")

        if st.button("Back to List"):
            st.session_state.page = "Students"
            st.rerun()

        # Layout: 2 columns
        col1, col2 = st.columns([1, 2])

        with col1:
            st.subheader("Enrolled Courses")

            # Get enrolled courses using Service
            student_course_service = StudentCourseService(session)
            # This returns StudentCourse objects, we can access .course relationship
            student_courses = student_course_service.read_studentcourse_by_student(
                student_id)

            if student_courses:
                course_data = []
                for sc in student_courses:
                    course = sc.course
                    course_data.append({
                        "Course": course.Name,
                        "Enrolled Date": sc.TimeStampUTC_Create.strftime("%Y-%m-%d")
                    })
                st.table(pd.DataFrame(course_data))
            else:
                st.info("Not enrolled in any courses.")

            st.subheader("Wellbeing Surveys")

            # Check permission for wellbeing data
            surveys = []
            if can_access_wellbeing:
                survey_service = SurveyService(session)
                user_role_name = auth_service.get_user_role(
                    current_user.Email) if current_user else 'Admin'

                try:
                    surveys = survey_service.read_survey_with_student_ID(
                        user_role_name, student_id)
                except Exception:
                    surveys = []

                if surveys:
                    # Sort surveys by date descending for display
                    surveys.sort(key=lambda x: x.Date, reverse=True)

                    survey_data = []
                    for s in surveys:
                        survey_data.append({
                            "Date": s.Date.strftime("%Y-%m-%d"),
                            "Stress Level": s.StressLevel,
                            "Sleep Hours": s.AvgSleepHours
                        })

                    survey_df = pd.DataFrame(survey_data)
                    st.dataframe(survey_df, hide_index=True)

                    # Charts for wellbeing
                    # Sort back to ascending for charts
                    survey_df_chart = survey_df.sort_values('Date')

                    tab1, tab2 = st.tabs(["Stress Level", "Sleep Hours"])
                    with tab1:
                        fig_stress = px.line(
                            survey_df_chart, x="Date", y="Stress Level", markers=True)
                        st.plotly_chart(fig_stress, use_container_width=True)
                    with tab2:
                        fig_sleep = px.line(
                            survey_df_chart, x="Date", y="Sleep Hours", markers=True)
                        st.plotly_chart(fig_sleep, use_container_width=True)
                else:
                    st.info("No survey data available.")
            else:
                st.warning(
                    "You do not have permission to view wellbeing data.")

        with col2:
            st.subheader("Academic Performance")

            # Attendance
            attendance_service = AttendanceService(session)
            attendance_records = attendance_service.read_attendance_by_student(
                student_id)

            if attendance_records:
                total_attended = sum(
                    a.SessionsAttended for a in attendance_records)

                total_sessions = 0
                for a in attendance_records:
                    module = a.module
                    if module:
                        total_sessions += module.SessionsPerWeek

                attendance_pct = StudentAnalyticsService.calculate_attendance_percentage(
                    total_attended, total_sessions)

                st.metric("Overall Attendance", f"{attendance_pct:.1f}%")
            else:
                st.info("No attendance records found.")

            # Assignments
            st.subheader("Assignments")

            assignment_service = AssignmentService(session)
            user_role_name = auth_service.get_user_role(
                current_user.Email) if current_user else 'Admin'

            try:
                submissions = assignment_service.get_submissions_by_student(
                    user_role_name, student_id)
            except Exception:
                submissions = []

            if submissions:
                assign_data = []
                for sub in submissions:
                    assignment = sub.assignment
                    module = assignment.module
                    assign_data.append({
                        "Module": module.Name,
                        "Assignment": assignment.Name,
                        "Grade": sub.GradePercentage,
                        "Submitted": sub.SubmittedTime.strftime("%Y-%m-%d")
                    })

                assign_df = pd.DataFrame(assign_data)
                st.dataframe(assign_df, hide_index=True)

                # Average grade
                avg_grade = StudentAnalyticsService.calculate_average_grade(
                    [s.GradePercentage for s in submissions]
                )
                if avg_grade is not None:
                    st.metric("Average Grade", f"{avg_grade:.1f}%")
            else:
                st.info("No assignment submissions found.")

        st.divider()

        # Time-series visualizations
        st.subheader("📈 Student Trends Over Time")

        if surveys:
            # Prepare time-series data
            time_series_data = []

            # Get the earliest survey date to calculate week numbers
            # surveys list was sorted descending, so last element is earliest
            earliest_date = surveys[-1].Date

            # Track cumulative grade for carrying forward
            last_grade = None

            # Iterate through surveys (chronological order)
            for survey in reversed(surveys):
                week_date = survey.Date
                # Calculate week number based on days since earliest survey (1-indexed)
                days_diff = (week_date - earliest_date).days
                week_num = (days_diff // 7) + 1

                # Get attendance for THIS SPECIFIC WEEK across all courses
                weekly_attendance = attendance_service.get_attendance_by_student_and_week(
                    student_id, week_num)

                # Calculate sessions attended this week
                sessions_attended_this_week = sum(
                    a.SessionsAttended for a in weekly_attendance)

                # Calculate sessions scheduled this week across enrolled modules
                # We need enrolled modules.
                # student_courses is already fetched.
                enrolled_course_ids = [sc.Course_ID for sc in student_courses]

                module_service = ModuleService(session)
                # We need get_modules_by_course for each course or all modules and filter.
                # ModuleService has get_modules_by_course(course_id).
                enrolled_modules = []
                for cid in enrolled_course_ids:
                    enrolled_modules.extend(
                        module_service.read_module_by_course(cid))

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

                try:
                    submissions_up_to_week = assignment_service.get_submissions_by_student_before_date(
                        user_role_name, student_id, week_end
                    )
                    grades = [s.GradePercentage for s in submissions_up_to_week]
                except PermissionError:
                    grades = []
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

                st.plotly_chart(fig1, width='stretch')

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
                st.plotly_chart(fig2, width='stretch')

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
                st.plotly_chart(fig3, width='stretch')

            with col4:
                # Chart 4: Sleep over time
                fig4 = px.line(
                    ts_df,
                    x='Date',
                    y='Sleep Hours',
                    title='Sleep Hours Over Time',
                    markers=True
                )
                st.plotly_chart(fig4, width='stretch')
        else:
            st.info("No time-series data available - need survey data.")
