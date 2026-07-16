"""
app.py
Main entry point for the Cloud-Based File Sharing Platform.
Run with:  streamlit run app.py
"""

from dotenv import load_dotenv
load_dotenv()  # loads variables from a local .env file, if present

import streamlit as st

import auth
import database
import dashboard
import download
import upload
from config import APP_NAME

st.set_page_config(page_title=APP_NAME, page_icon="☁️", layout="wide")

# ---------------------------------------------------------------------------
# Initialise database (idempotent)
# ---------------------------------------------------------------------------
database.init_db()

# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------
if "user" not in st.session_state:
    st.session_state.user = None


def _login_form():
    st.subheader("Login")
    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login", type="primary")

    if submitted:
        success, result = auth.login_user(email, password)
        if success:
            st.session_state.user = result
            st.rerun()
        else:
            st.error(result)


def _register_form():
    st.subheader("Create an Account")
    with st.form("register_form"):
        name = st.text_input("Full Name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        confirm = st.text_input("Confirm Password", type="password")
        submitted = st.form_submit_button("Register", type="primary")

    if submitted:
        if password != confirm:
            st.error("Passwords do not match.")
        else:
            success, message = auth.register_user(name, email, password)
            if success:
                st.success(message)
            else:
                st.error(message)


def render_auth_screens():
    st.title(f"☁️ {APP_NAME}")
    st.caption("Secure. Centralized. Anywhere access.")

    tab_login, tab_register = st.tabs(["Login", "Register"])
    with tab_login:
        _login_form()
    with tab_register:
        _register_form()


def render_app(user):
    st.sidebar.title(f"☁️ {APP_NAME}")
    st.sidebar.write(f"Signed in as **{user['Name']}**")

    page = st.sidebar.radio(
        "Navigate",
        ["Dashboard", "Upload", "My Files", "Shared Files", "User Profile"],
    )

    st.sidebar.divider()
    if st.sidebar.button("Logout"):
        database.log_activity(user["UserID"], "LOGOUT", "User logged out")
        st.session_state.user = None
        st.rerun()

    if page == "Dashboard":
        dashboard.render_dashboard(user)
    elif page == "Upload":
        upload.render_upload_page(user)
    elif page == "My Files":
        download.render_my_files_page(user)
    elif page == "Shared Files":
        st.header("🔗 Shared Files")
        st.write("Generate a share link for any file from the **My Files** page, "
                  "then open this app with `?share=<token>` in the URL to test it "
                  "as a recipient would (no login required on that link).")
    elif page == "User Profile":
        dashboard.render_profile_page(user)


def main():
    # Public share-link access does not require login
    query_params = st.query_params
    if "share" in query_params:
        download.render_shared_file_page(query_params["share"])
        return

    if st.session_state.user is None:
        render_auth_screens()
    else:
        render_app(st.session_state.user)


if __name__ == "__main__":
    main()
