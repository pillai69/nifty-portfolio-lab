import streamlit as st
from style import init_theme, inject_css, navbar
from chatpop import chat_popover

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
    chat_popover(pages[1])
nav.run()