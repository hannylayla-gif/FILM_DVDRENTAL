import streamlit as st

st.set_page_config(
    page_title="DVDRental Dashboard",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Pages
dashboard        = st.Page("pages/1_film_profile.py",            title="Film Profile & Characteristics", icon="🎬", default=True)
dashboard_jova   = st.Page("pages/Category Performance.py",      title="Category Performance",           icon="📊")
dashboard_agni   = st.Page("pages/Rental Behavior by Film.py",   title="Rental Behavior by Film",        icon="🎥")
dashboard_helen  = st.Page("pages/Revenue & Profitability.py",   title="Revenue & Profitability",        icon="💰")
about            = st.Page("pages/2_about.py",                   title="About",                          icon="ℹ️")

pg = st.navigation([dashboard, dashboard_jova, dashboard_agni, dashboard_helen, about])
pg.run()