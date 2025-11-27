import streamlit as st
import streamlit_authenticator as stauth
import yaml
from yaml.loader import SafeLoader
import sys
import os
import pandas as pd
import plotly.express as px

# Ensure project root is on sys.path for imports
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app.auth.auth_service import AuthService
from app.db.database import Database
from app.views import students, courses, student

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
    authenticator.login(fields={'Form name': 'Login', 'Username': 'Email', 'Password': 'Password', 'Login': 'Login'})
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
        page_options = ["Home", "Students", "Courses"]
        
        # Handle Student detail page back button
        if st.session_state.page == "Student":
            if st.button("← Back to Students"):
                st.session_state.page = "Students"
                st.rerun()
        
        # Navigation radio - always visible
        selected_page = st.radio(
            "Go to", 
            page_options, 
            index=page_options.index(st.session_state.page) if st.session_state.page in page_options else 0,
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
        
        # Display role-based information
        st.info(f"**Your Role:** {user_role}")
        
        # Example data to verify pandas and plotly
        data = pd.DataFrame({
            'Day': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'],
            'Attendance': [90, 85, 88, 92, 80]
        })

        st.subheader("Attendance Overview (Demo)")
        fig = px.bar(data, x='Day', y='Attendance', title="Weekly Attendance")
        st.plotly_chart(fig)

    elif page == "Students":
        students.render(db)

    elif page == "Courses":
        courses.render(db)

    elif page == "Student":
        student.render(db, st.session_state.student_id)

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