import streamlit as st
import streamlit_authenticator as stauth
import yaml
from yaml.loader import SafeLoader
import sys
import os
import math
from app.services.alert_list import AlertListService
from app.db.database import Database

# Ensure project root is on sys.path for imports
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app.auth.auth_service import AuthService


# Page Configuration
st.set_page_config(
    page_title="Student Wellbeing System",
    page_icon=None,
    layout="wide"
)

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

# Initialize auth service and load configs
auth_service = get_auth_service()
cookie_config = load_cookie_config()

# Build credentials from database
credentials = auth_service.build_credentials_config()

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
    
    # Sidebar with user info and logout
    with st.sidebar:
        st.write(f"**Logged in as:** {name}")
        st.write(f"**Email:** {username}")
        st.write(f"**Role:** {user_role}")
        st.divider()
        authenticator.logout('Logout', 'sidebar')
    
    # Main content area
    st.success(f"Welcome, {name}!")
    
    # Display role-based information
    st.info(f"""
    **Your Role:** {user_role}
    
    This role information is stored in `st.session_state['user_role']` and can be used 
    to route you to your personalised dashboard.
    """)
    
    # Placeholder content based on role (Nirmit to replace)
    st.divider()
    st.subheader("Dashboard Area")
    
    if user_role == 'Admin':
        st.write("**Admin Dashboard** - You have full system access.")
    elif user_role == 'AI Course Director':
        st.write("**AI Course Director Dashboard** - Manage AI course students and analytics.")
    elif user_role == 'Engineering Course Director':
        st.write("**Engineering Course Director Dashboard** - Manage Engineering course students and analytics.")
    elif user_role == 'Wellbeing Officer':
        st.write("**Wellbeing Officer Dashboard** - Monitor student wellbeing across all courses.")
    else:
        st.write(f"**{user_role} Dashboard**")
    
    st.write("*Dashboard content will be implemented here based on your role.*")

    st.subheader("Alert list: Students should be more aware of")

    # ---------- 列标题 ----------
    col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 2])  # 👉 最后一列拉宽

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

    alert_service = AlertListService(session)
    alert_items = alert_service.get_alert_list()
    alert_reason_strings = alert_service.generate_alert_report()

    # Pagination Setup
    items_per_page = 15
    total_pages = math.ceil(len(alert_items) / items_per_page)

    # Hold the page in session_state
    if "alert_page" not in st.session_state:
        st.session_state["alert_page"] = 1

    current_page = st.session_state["alert_page"]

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

    # ---------- Pagination Buttons (bottom) ----------
    st.markdown("---")
    page_col1, page_col2, page_col3 = st.columns([1, 2, 1])

    with page_col1:
        if st.button("⬅ Previous Page", disabled=current_page == 1):
            st.session_state["alert_page"] -= 1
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

    # close session when done
    try:
        session.close()
    except Exception:
        pass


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
