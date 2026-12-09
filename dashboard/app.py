import streamlit as st

# Application configuration
st.set_page_config(
    page_title="Aviation Wildlife Strike Risk Management",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Define dashboard navigation
pages = [
    st.Page(
        "pages/1_Wildlife_Strike_Overview.py",
        title="Wildlife Strike Overview",
        icon="📊",
        default=True
    ),
    st.Page(
        "pages/2_Damage_Risk_Prediction.py",
        title="Damage Risk Prediction",
        icon="🎯"
    ),
    st.Page(
        "pages/3_Mitigation_Decision_Support.py",
        title="Mitigation Decision Support",
        icon="🛡️"
    )
]

# Sidebar information
with st.sidebar:
    st.title("✈️ Aviation Wildlife")
    st.caption("Risk Management Dashboard")
    st.divider()
    st.caption("Data Source: FAA Wildlife Strike Data")
    st.caption("Enterprise Analytics | Final Project")

# Run selected page
navigation = st.navigation(pages)
navigation.run()
