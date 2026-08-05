"""
pages/login.py
---------------
Sprint 7: Authentication. Toggles between Login and Register forms
in a single centered column so it doesn't look like the rest of the
wide-layout dashboard pages. app.py only includes this page in the
navigation when the user is NOT logged in, so this page becomes
unreachable the moment login succeeds — the "already logged in"
branch below is just a defensive fallback, not the normal path.
"""

import streamlit as st

from utils.helper import load_css
from utils.auth import login_user, register_user, is_logged_in
from config import APP_NAME, APP_ICON

load_css()

if is_logged_in():
    st.success(f"You're already logged in as **{st.session_state.get('full_name')}**.")
    st.stop()

st.markdown(
    f"""
    <div style="text-align:center; padding: 20px 0 10px 0;">
        <div style="font-size:40px;">{APP_ICON}</div>
        <div style="font-size:20px; font-weight:700; color:var(--text-primary);">{APP_NAME}</div>
        <div style="font-size:13px; color:var(--text-secondary);">Sign in to manage your finances</div>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_login, tab_register = st.tabs(["🔐 Log In", "✍️ Register"])

with tab_login:
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Log In", use_container_width=True)

        if submitted:
            success, message = login_user(username, password)
            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

with tab_register:
    with st.form("register_form"):
        r_full_name = st.text_input("Full Name")
        r_username = st.text_input("Choose a Username")
        r_email = st.text_input("Email")
        r_password = st.text_input("Choose a Password", type="password")
        r_password_confirm = st.text_input("Confirm Password", type="password")
        submitted = st.form_submit_button("Create Account", use_container_width=True)

        if submitted:
            if r_password != r_password_confirm:
                st.error("Passwords do not match.")
            else:
                success, message = register_user(r_username, r_email, r_password, r_full_name)
                if success:
                    st.success(message + " Switch to the Log In tab above.")
                else:
                    st.error(message)
