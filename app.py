import streamlit as st
import pandas as pd
import plotly.express as px

st.title("Student Wellbeing Prototype")
st.write("Welcome to the Student Wellbeing System.")

st.sidebar.header("Navigation")
st.sidebar.write("Use the sidebar to navigate.")

# Example data to verify pandas and plotly
data = pd.DataFrame({
    'Day': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'],
    'Attendance': [90, 85, 88, 92, 80]
})

st.subheader("Attendance Overview (Demo)")
fig = px.bar(data, x='Day', y='Attendance', title="Weekly Attendance")
st.plotly_chart(fig)
