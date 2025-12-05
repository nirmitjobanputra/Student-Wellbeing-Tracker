from app.models.models import Student, Course, Module, Attendance, AssignmentSubmission, Assignment, Survey, User
from app.services.student_analytics_service import StudentAnalyticsService
from app.views import students, modules, student
from app.db.database import Database
from app.auth.auth_service import AuthService
from app.repositories.user_repo import UserRepo
import streamlit as st
import streamlit_authenticator as stauth
import yaml
from yaml.loader import SafeLoader
import sys
import os
import math
from app.services.alert_list import AlertListService
from app.db.database import Database
import pandas as pd
import plotly.express as px

# Ensure project root is on sys.path for imports
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


# Page Configuration
st.set_page_config(
    page_title="Student Wellbeing System",
    page_icon=None,
    layout="wide"
)

# Initialize database


@st.cache_resource
def get_database():
    """Get cached Database instance."""
    return Database(Database.db_url)


db = get_database()

# Load Authentication Configuration


@st.cache_resource
def get_auth_service():
    """Get cached AuthService instance."""
    return AuthService()


@st.cache_data
def load_cookie_config():
    """Load cookie settings from config.yaml."""
    config_path = os.path.join(PROJECT_ROOT, 'config.yaml')
    with open(config_path) as file:
        config = yaml.load(file, Loader=SafeLoader)
    return config


@st.cache_data(ttl=300)  # Cache for 5 minutes
def get_credentials(_auth_service):
    """Get cached credentials from database."""
    return _auth_service.build_credentials_config()


# Initialize auth service and load configs
auth_service = get_auth_service()
cookie_config = load_cookie_config()

# Build credentials from database (cached)
credentials = get_credentials(auth_service)

# Create Authenticator
authenticator = stauth.Authenticate(
    credentials,
    cookie_config['cookie']['name'],
    cookie_config['cookie']['key'],
    cookie_config['cookie']['expiry_days'],
    auto_hash=False  # Passwords are already hashed with bcrypt in the database
)

# Login UI
st.title("Student Wellbeing System")

# Render login widget
try:
    authenticator.login(fields={
                        'Form name': 'Login', 'Username': 'Email', 'Password': 'Password', 'Login': 'Login'})
except Exception as e:
    st.error(f"Authentication error: {e}")

# Handle Authentication Status
if st.session_state.get('authentication_status'):
    # User is authenticated
    username = st.session_state.get('username')  # This is the email
    name = st.session_state.get('name')
    roles = st.session_state.get('roles', [])

    # Get the user's role (first role in the list)
    user_role = roles[0] if roles else auth_service.get_user_role(username)

    # Store role in session state for dashboard routing
    st.session_state['user_role'] = user_role

    # Fetch and store current user object for authorization
    current_user = None
    with db.get_session() as session:
        user_repo = UserRepo(session)
        users = session.query(User).filter(User.Email == username).all()
        if users:
            # Store user data in session (can't store SQLAlchemy object directly)
            current_user = users[0]
            st.session_state['current_user_id'] = current_user.User_ID

    # Initialize session state for page navigation
    if "page" not in st.session_state:
        st.session_state.page = "Home"

    # Sidebar with user info and logout
    with st.sidebar:
        st.write(f"**Logged in as:** {name}")
        st.write(f"**Email:** {username}")
        st.write(f"**Role:** {user_role}")
        st.divider()
        authenticator.logout('Logout', 'sidebar')

        # Navigation
        st.header("Navigation")
        page_options = ["Home", "Students", "Modules"]

        # Handle Student detail page back button
        if st.session_state.page == "Student":
            if st.button("← Back to Students"):
                st.session_state.page = "Students"
                st.rerun()

        # Navigation radio - always visible
        selected_page = st.radio(
            "Go to",
            page_options,
            index=page_options.index(
                st.session_state.page) if st.session_state.page in page_options else 0,
            key="page_navigation"
        )

        # Update page state when selection changes
        if selected_page != st.session_state.page and st.session_state.page != "Student":
            st.session_state.page = selected_page
            st.rerun()

    # Main content area - Display dashboard based on selected page
    page = st.session_state.page

    if page == "Home":
        st.success(f"Welcome, {name}!")
        st.subheader("Cohort Analytics Dashboard")

        with db.get_session() as session:
            # Get all students and modules
            all_students = session.query(Student).all()
            all_modules = session.query(Module).all()

            if not all_students:
                st.warning("No student data available.")
            else:
                # Chart 1: Attendance vs Average Grade (Binned)
                st.subheader("📊 Attendance vs Average Grade Across Cohort")

                chart_data = []
                for student in all_students:
                    # Calculate overall attendance
                    attendance_records = session.query(Attendance).filter(
                        Attendance.Student_ID == student.Student_ID
                    ).all()

                    total_attended = sum(
                        a.SessionsAttended for a in attendance_records)

                    # Get total sessions from all modules
                    total_sessions = 0
                    for module in all_modules:
                        total_sessions += StudentAnalyticsService.calculate_total_sessions(
                            module.Weeks, module.SessionsPerWeek
                        )

                    attendance_pct = StudentAnalyticsService.calculate_attendance_percentage(
                        total_attended, total_sessions
                    )

                    # Calculate average grade across all assignments
                    all_assignments = session.query(Assignment).all()
                    assignment_ids = [a.Assignment_ID for a in all_assignments]

                    if assignment_ids:
                        submissions = session.query(AssignmentSubmission).filter(
                            AssignmentSubmission.Student_ID == student.Student_ID,
                            AssignmentSubmission.Assignment_ID.in_(
                                assignment_ids)
                        ).all()

                        grades = [s.GradePercentage for s in submissions]
                        avg_grade = StudentAnalyticsService.calculate_average_grade(
                            grades)

                        if avg_grade is not None:
                            chart_data.append({
                                'Student': f"{student.First_Name} {student.Last_Name}",
                                'Attendance %': attendance_pct,
                                'Average Grade': avg_grade
                            })

                if chart_data:
                    chart_df = pd.DataFrame(chart_data)
                    chart_df['Attendance Bin'] = chart_df['Attendance %'].apply(
                        StudentAnalyticsService.get_attendance_percentile_bin
                    )

                    grouped = chart_df.groupby('Attendance Bin', observed=False)[
                        'Average Grade'].mean().reset_index()
                    grouped['Average Grade'] = grouped['Average Grade'].fillna(
                        0)

                    fig1 = px.bar(
                        grouped,
                        x='Attendance Bin',
                        y='Average Grade',
                        title='Average Grade by Attendance Percentile',
                        labels={
                            'Average Grade': 'Average Grade (%)', 'Attendance Bin': 'Attendance Range'}
                    )
                    fig1.update_layout(xaxis_tickangle=-45)
                    st.plotly_chart(fig1, width='stretch')
                else:
                    st.info(
                        "No grade data available for attendance vs grade chart.")

                # Chart 2: Average Sleep vs Average Grade
                st.subheader("😴 Average Sleep vs Average Grade")

                sleep_grade_data = []
                for student in all_students:
                    surveys = session.query(Survey).filter(
                        Survey.Student_ID == student.Student_ID
                    ).all()

                    sleep_hours = [
                        s.AvgSleepHours for s in surveys if s.AvgSleepHours is not None]
                    avg_sleep = StudentAnalyticsService.calculate_average_sleep(
                        sleep_hours)

                    # Get average grade (reuse from above logic)
                    all_assignments = session.query(Assignment).all()
                    assignment_ids = [a.Assignment_ID for a in all_assignments]

                    if assignment_ids:
                        submissions = session.query(AssignmentSubmission).filter(
                            AssignmentSubmission.Student_ID == student.Student_ID,
                            AssignmentSubmission.Assignment_ID.in_(
                                assignment_ids)
                        ).all()

                        grades = [s.GradePercentage for s in submissions]
                        avg_grade = StudentAnalyticsService.calculate_average_grade(
                            grades)

                        if avg_sleep is not None and avg_grade is not None:
                            sleep_grade_data.append({
                                'Student': f"{student.First_Name} {student.Last_Name}",
                                'Average Sleep (hours)': avg_sleep,
                                'Average Grade': avg_grade
                            })

                if sleep_grade_data:
                    sleep_df = pd.DataFrame(sleep_grade_data)
                    fig2 = px.scatter(
                        sleep_df,
                        x='Average Sleep (hours)',
                        y='Average Grade',
                        title='Average Grade vs Sleep Hours',
                        labels={
                            'Average Grade': 'Average Grade (%)', 'Average Sleep (hours)': 'Avg Sleep (hours)'},
                        hover_data=['Student']
                    )
                    st.plotly_chart(fig2, width='stretch')
                else:
                    st.info("No sleep/grade data available.")

                # Chart 3: Average Stress vs Average Sleep
                st.subheader("😰 Average Stress vs Average Sleep")

                stress_sleep_data = []
                for student in all_students:
                    surveys = session.query(Survey).filter(
                        Survey.Student_ID == student.Student_ID
                    ).all()

                    sleep_hours = [
                        s.AvgSleepHours for s in surveys if s.AvgSleepHours is not None]
                    stress_levels = [
                        s.StressLevel for s in surveys if s.StressLevel is not None]

                    avg_sleep = StudentAnalyticsService.calculate_average_sleep(
                        sleep_hours)
                    avg_stress = StudentAnalyticsService.calculate_average_stress(
                        stress_levels)

                    if avg_sleep is not None and avg_stress is not None:
                        stress_sleep_data.append({
                            'Student': f"{student.First_Name} {student.Last_Name}",
                            'Average Sleep (hours)': avg_sleep,
                            'Average Stress Level': avg_stress
                        })

                if stress_sleep_data:
                    stress_df = pd.DataFrame(stress_sleep_data)
                    fig3 = px.scatter(
                        stress_df,
                        x='Average Sleep (hours)',
                        y='Average Stress Level',
                        title='Stress Level vs Sleep Hours',
                        labels={
                            'Average Stress Level': 'Avg Stress (1-5)', 'Average Sleep (hours)': 'Avg Sleep (hours)'},
                        hover_data=['Student']
                    )
                    st.plotly_chart(fig3, width='stretch')
                else:
                    st.info("No stress/sleep data available.")
                
                st.subheader("Alert list: Students should be more aware of")
                # ---------- Titles of Columns ----------
                col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 2])  # Adjust column widths as needed
                
                st.subheader("Alert list: Students should be more aware of")
                # ---------- Titles of Columns ----------
                col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 2])  # Adjust column widths as needed

                col1.write("No.")
                col2.write("Student ID")
                col3.write("Student Name")
                col4.write("Module Name")
                col5.write("Reason")
                col1.write("No.")
                col2.write("Student ID")
                col3.write("Student Name")
                col4.write("Module Name")
                col5.write("Reason")


                # ---------- Display Alert list ----------
                # Create a real SQLAlchemy session bound to the local sqlite DB
                db_path = os.path.join(PROJECT_ROOT, 'pai_group.db')
                db_url = f"sqlite:///{db_path}"
                db = Database(db_url)
                session = db.Session()
                # ---------- Display Alert list ----------
                # Create a real SQLAlchemy session bound to the local sqlite DB
                db_path = os.path.join(PROJECT_ROOT, 'pai_group.db')
                db_url = f"sqlite:///{db_path}"
                db = Database(db_url)
                session = db.Session()

                alert_service = AlertListService(session)
                alert_items = alert_service.get_alert_list()
                alert_reason_strings = alert_service.generate_alert_report()
                alert_service = AlertListService(session)
                alert_items = alert_service.get_alert_list()
                alert_reason_strings = alert_service.generate_alert_report()

                # Pagination Setup
                items_per_page = 15
                total_pages = math.ceil(len(alert_items) / items_per_page)
                # Pagination Setup
                items_per_page = 15
                total_pages = math.ceil(len(alert_items) / items_per_page)

                # Hold the page in session_state
                if "alert_page" not in st.session_state:
                    st.session_state["alert_page"] = 1
                # Hold the page in session_state
                if "alert_page" not in st.session_state:
                    st.session_state["alert_page"] = 1

                current_page = st.session_state["alert_page"]
                current_page = st.session_state["alert_page"]

                # Slice data for the current page
                start = (current_page - 1) * items_per_page
                end = start + items_per_page
                page_alerts = alert_items[start:end]
                page_reasons = alert_reason_strings[start:end]
                # Slice data for the current page
                start = (current_page - 1) * items_per_page
                end = start + items_per_page
                page_alerts = alert_items[start:end]
                page_reasons = alert_reason_strings[start:end]

                # Display rows
                for idx, (alert, reason) in enumerate(zip(page_alerts, page_reasons), start=start+1):
                    c1, c2, c3, c4, c5 = st.columns([1, 1, 1, 1, 2])
                    c1.write(idx)
                    c2.write(alert.get("Student_ID"))
                    c3.write(f"{alert.get('First_Name','')} {alert.get('Last_Name','')}")
                    c4.write(alert.get("Course_Name", ""))
                    c5.write(reason)
                # Display rows
                for idx, (alert, reason) in enumerate(zip(page_alerts, page_reasons), start=start+1):
                    c1, c2, c3, c4, c5 = st.columns([1, 1, 1, 1, 2])
                    c1.write(idx)
                    c2.write(alert.get("Student_ID"))
                    c3.write(f"{alert.get('First_Name','')} {alert.get('Last_Name','')}")
                    c4.write(alert.get("Course_Name", ""))
                    c5.write(reason)

                # ---------- Pagination Buttons (bottom) ----------
                st.markdown("---")
                page_col1, page_col2, page_col3 = st.columns([1, 2, 1])
                # ---------- Pagination Buttons (bottom) ----------
                st.markdown("---")
                page_col1, page_col2, page_col3 = st.columns([1, 2, 1])

                with page_col1:
                    if st.button("⬅ Previous Page", disabled=current_page == 1):
                        st.session_state["alert_page"] -= 1
                        st.rerun()
                with page_col1:
                    if st.button("⬅ Previous Page", disabled=current_page == 1):
                        st.session_state["alert_page"] -= 1
                        st.rerun()

                with page_col3:
                    if st.button("Next Page ➡", disabled=current_page == total_pages):
                        st.session_state["alert_page"] += 1
                        st.rerun()
                with page_col3:
                    if st.button("Next Page ➡", disabled=current_page == total_pages):
                        st.session_state["alert_page"] += 1
                        st.rerun()

                # Show current page info
                page_col2.markdown(
                    f"<div style='text-align:center; font-size:16px;'>Page {current_page} / {total_pages}</div>",
                    unsafe_allow_html=True
                )
                # Show current page info
                page_col2.markdown(
                    f"<div style='text-align:center; font-size:16px;'>Page {current_page} / {total_pages}</div>",
                    unsafe_allow_html=True
                )

    # close session when done
    try:
        session.close()
    except Exception:
        pass


    elif page == "Students":
        # Pass current user ID for authorization
        current_user_id = st.session_state.get('current_user_id')
        students.render(db, current_user_id)

    elif page == "Modules":
        # Pass current user ID for authorization
        current_user_id = st.session_state.get('current_user_id')
        modules.render(db, current_user_id)

    elif page == "Student":
        # Pass current user ID for authorization
        current_user_id = st.session_state.get('current_user_id')
        student.render(db, st.session_state.student_id, current_user_id)


elif st.session_state.get('authentication_status') is False:
    # Failed login attempt
    st.error('Email or password is incorrect')

elif st.session_state.get('authentication_status') is None:
    # No login attempt yet
    st.warning('Please enter your email and password to login')

    # Show available test credentials (remove in production)
    with st.expander("Test Credentials (Development Only)"):
        st.markdown("""
        | Email | Password | Role |
        |-------|----------|------|
        | `admin@warwick.ac.uk` | `admin123` | Admin |
        | `ai.director@warwick.ac.uk` | `director123` | AI Course Director |
        | `eng.director@warwick.ac.uk` | `director123` | Engineering Course Director |
        | `wellbeing@warwick.ac.uk` | `wellbeing123` | Wellbeing Officer |
        """)
