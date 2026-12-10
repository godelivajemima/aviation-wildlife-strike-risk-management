import streamlit as st

# 1. Application configuration
st.set_page_config(
    page_title="Aviation Wildlife Strike Risk Management",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Global design system
st.markdown("""
<style>

    /* Main content spacing */
    .block-container {
        max-width: 1600px;
        padding-top: 3rem;
        padding-bottom: 3rem;
        padding-left: 2.5rem;
        padding-right: 2.5rem;
    }

    /* Page headings */
    .stMain h1 {
        font-size: 2.5rem;
        font-weight: 750;
        letter-spacing: -1.2px;
        color: #102A43;
    }

    .stMain h2 {
        font-size: 1.65rem;
        font-weight: 650;
        letter-spacing: -0.5px;
        color: #102A43;
    }

    .stMain h3 {
        font-weight: 600;
        color: #102A43;
    }

    /* KPI cards */
    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #DCE4EC;
        border-top: 4px solid #3478B8;
        border-radius: 12px;
        padding: 1.25rem;
        box-shadow: 0 3px 10px rgba(16, 42, 67, 0.05);
        min-height: 120px;
    }

    [data-testid="stMetricLabel"] {
        font-size: 0.9rem;
        font-weight: 500;
        color: #526779;
    }

    [data-testid="stMetricValue"] {
        font-weight: 700;
        letter-spacing: -1px;
        color: #102A43;
    }

    /* Chart containers */
    [data-testid="stPlotlyChart"] {
        background-color: #FFFFFF;
        border: 1px solid #DCE4EC;
        border-radius: 12px;
        padding: 0.75rem;
        box-shadow: 0 3px 10px rgba(16, 42, 67, 0.04);
    }

    /* Dataframe containers */
    [data-testid="stDataFrame"] {
        border: 1px solid #DCE4EC;
        border-radius: 10px;
        overflow: hidden;
    }

    /* Sidebar branding */
    .brand-eyebrow {
        color: #8FBCE8;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 0.75rem;
    }

    .brand-title {
        color: #FFFFFF;
        font-size: 1.55rem;
        font-weight: 700;
        line-height: 1.25;
        letter-spacing: -0.5px;
        margin-bottom: 0.5rem;
    }

    .brand-subtitle {
        color: #AABFD2;
        font-size: 0.85rem;
        line-height: 1.6;
    }

    .sidebar-label {
        color: #8FBCE8;
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-bottom: 0.5rem;
    }

    .sidebar-source {
        color: #D4E1ED;
        font-size: 0.82rem;
        line-height: 1.6;
    }

    /* Buttons */
    .stMain .stButton button,
    .stMain .stFormSubmitButton button {
        border-radius: 8px;
        font-weight: 600;
        min-height: 44px;
    }

    /* Dividers */
    .stMain hr {
        border-color: #DCE4EC;
        margin-top: 1.5rem;
        margin-bottom: 1.5rem;
    }

    /* Responsive layout */
    @media (max-width: 768px) {
        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
            padding-top: 2.5rem;
        }

        .stMain h1 {
            font-size: 2rem;
        }
    }

</style>
""", unsafe_allow_html=True)

# 3. Define dashboard navigation
pages = [
    st.Page(
        "pages/1_Wildlife_Strike_Overview.py",
        title="01 Overview",
        default=True
    ),
    st.Page(
        "pages/2_Damage_Risk_Prediction.py",
        title="02 Risk Prediction",
        url_path="Damage_Risk_Prediction"
    ),
    st.Page(
        "pages/3_Mitigation_Decision_Support.py",
        title="03 Mitigation Strategy",
        url_path="Mitigation_Decision_Support"
    )
]

# 4. Sidebar branding
with st.sidebar:

    st.markdown("""
    <div class="brand-eyebrow">
        Aviation Intelligence
    </div>

    <div class="brand-title">
        Wildlife Risk<br>
        Management
    </div>

    <div class="brand-subtitle">
        Aviation Safety Analytics<br>
        Decision Support Dashboard
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("""
    <div class="sidebar-label">
        Project Information
    </div>

    <div class="sidebar-source">
        Data Source: FAA Wildlife Strike Data<br>
        Historical Coverage: 1990–2026<br><br>
        Enterprise Analytics<br>
        Final Project
    </div>
    """, unsafe_allow_html=True)

    st.divider()

# 5. Run selected page
navigation = st.navigation(pages)
navigation.run()
