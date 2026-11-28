import streamlit as st
from style import init_theme, inject_css, navbar, assistant_fab

st.set_page_config(page_title="Nifty Portfolio Lab", page_icon=":material/show_chart:",
                   layout="wide", initial_sidebar_state="collapsed")
init_theme()
inject_css()

pages = [
    st.Page("dashboard.py", title="Dashboard", default=True),
    st.Page("assistant.py", title="Assistant", url_path="assistant"),
    st.Page("about.py", title="About", url_path="about"),
]
nav = st.navigation(pages, position="hidden")
navbar(pages, nav)
if nav.title != "Assistant":
    assistant_fab(pages[1])
nav.run()