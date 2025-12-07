"""
Modules View - Display module information and enrolled students.
This view allows users to:
- Select a module from a dropdown list
- View all students enrolled in the selected module (via their course enrollment)
- Click on a student to navigate to their detailed profile
- Visualize the relationship between attendance and average grades for that student

  Using a bar chart grouped by attendance percentile (0-10%, 10-20%, etc.) this view is in
  essence at a student view what was the attendance percentile for a given period and how the 
  grades relate.
  
All business logic (attendance calculation, grade averaging, binning) is handled
by StudentAnalyticsService.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from typing import Optional
from app.db.database import Database
from app.services.student_analytics_service import StudentAnalyticsService
from app.services.authorization_service import AuthorizationService
from app.services.module_service import ModuleService
from app.services.studentcourse_service import StudentCourseService
from app.services.assignment_service import AssignmentService
from app.services.attendance_service import AttendanceService
from app.services.user_service import UserService


def render(db: Database, current_user_id: Optional[int] = None):
    """Render the Modules view."""
    st.subheader("Modules")

    # Load modules from database - filtered by authorization
    with db.get_session() as session:
        # Fetch user within this session to avoid detached instance error
        current_user = None
        if current_user_id is not None:
            user_service = UserService(session)
            try:
                current_user = user_service.read_user(current_user_id)
            except LookupError:
                current_user = None

        # Get accessible modules based on user role
        auth_service = AuthorizationService(session)
        accessible_module_ids = auth_service.get_accessible_modules(
            current_user)

        # Filter modules to only accessible ones
        module_service = ModuleService(session)
        all_modules = module_service.list_module()
        modules = [m for m in all_modules if m.Module_ID in accessible_module_ids]

        if not modules:
            st.warning("No modules found in the database.")
            return

        # Create dropdown for module selection
        module_options = {m.Name: m.Module_ID for m in modules}
        selected_module_name = st.selectbox(
            "Select a Module",
            options=list(module_options.keys()),
            placeholder="Choose a module..."
        )

        if selected_module_name:
            selected_module_id = module_options[selected_module_name]

            # Get the selected module to find its course
            selected_module = module_service.read_module(selected_module_id)

            # Get students enrolled in the module's course using Service
            student_course_service = StudentCourseService(session)
            # This returns StudentCourse objects, we can access .student relationship
            student_courses = student_course_service.read_studentcourse_by_course(
                selected_module.Course_ID)
            
            student_courses = [sc for sc in student_courses if sc.student is not None]

            st.subheader(f"Students in {selected_module_name}")

            if student_courses:
                # Build dataframe with student IDs for reference
                students_data = pd.DataFrame([
                    {
                        'ID': sc.student.Student_ID,
                        'First Name': sc.student.First_Name,
                        'Last Name': sc.student.Last_Name,
                        'Enrolled': sc.TimeStampUTC_Create
                    }
                    for sc in student_courses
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

                # Get module details for sessions calculation
                total_sessions = StudentAnalyticsService.calculate_total_sessions(
                    selected_module.Weeks, selected_module.SessionsPerWeek)

                # Get assignments for this module
                assignment_service = AssignmentService(session)
                # We need a role for assignment service.
                # For now, we use the user's role if available, or 'Admin' if we trust the view logic (which is guarded by auth service above)
                # Ideally we pass the actual role.
                user_role_name = auth_service.get_user_role(
                    current_user.Email) if current_user else 'Admin'

                try:
                    module_assignments = assignment_service.read_assignment_by_module(
                        user_role_name, selected_module_id)
                except Exception:
                    # Fallback or handle permission error
                    module_assignments = []

                assignment_ids = [a.Assignment_ID for a in module_assignments]

                attendance_service = AttendanceService(session)

                # Calculate attendance percentage and average grade for each student
                chart_data = []
                for sc in student_courses:
                    student = sc.student
                    student_id = student.Student_ID

                    # Calculate attendance percentage using service
                    attendance_records = attendance_service.get_attendance_by_module_and_student(
                        selected_module_id, student_id
                    )

                    total_attended = sum(
                        a.SessionsAttended for a in attendance_records)
                    attendance_pct = StudentAnalyticsService.calculate_attendance_percentage(
                        total_attended, total_sessions)

                    # Calculate average grade using service
                    if assignment_ids:
                        try:
                            submissions = assignment_service.get_submissions(
                                user_role_name, student_id, assignment_ids)
                            grades = [s.GradePercentage for s in submissions]
                        except PermissionError:
                            grades = []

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
                    st.plotly_chart(fig, width='stretch')
                else:
                    st.info("No grade data available for this module.")
            else:
                st.warning(
                    f"No students are registered in {selected_module_name}.")