"""
utils/auth.py
--------------
Sprint 7: Authentication. Rolled by hand with bcrypt rather than a
third-party auth widget, so we have full control over the session
flow and it stays consistent with the rest of the app's patterns.

Session state keys used:
  st.session_state["logged_in"]  -> bool
  st.session_state["user_id"]    -> int
  st.session_state["username"]   -> str
  st.session_state["full_name"]  -> str
"""

import bcrypt
import streamlit as st

from database import get_session
from models import User, UserSettings


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except (ValueError, TypeError):
        # Handles the old placeholder "not-set-yet" hash from Sprint
        # 1-6's demo_user gracefully, instead of crashing.
        return False


def register_user(username: str, email: str, password: str, full_name: str = "") -> tuple[bool, str]:
    """Returns (success, message)."""
    if not username or not email or not password:
        return False, "Username, email, and password are all required."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."

    with get_session() as db:
        if db.query(User).filter(User.username == username).first():
            return False, "That username is already taken."
        if db.query(User).filter(User.email == email).first():
            return False, "That email is already registered."

        db.add(User(
            username=username,
            email=email,
            password_hash=hash_password(password),
            full_name=full_name,
            role="user",
        ))
    return True, "Account created! You can now log in."


def login_user(username: str, password: str) -> tuple[bool, str]:
    """Returns (success, message). On success, populates session_state."""
    with get_session() as db:
        user = db.query(User).filter(User.username == username).first()
        if not user or not verify_password(password, user.password_hash):
            return False, "Incorrect username or password."
        if not user.is_active:
            return False, "This account has been deactivated."

        st.session_state["logged_in"] = True
        st.session_state["user_id"] = user.id
        st.session_state["username"] = user.username
        st.session_state["full_name"] = user.full_name or user.username

        # Load (or create, for pre-Sprint-8 accounts) this user's
        # settings and stash them in session state so load_css() and
        # format_money() can read currency/theme without a DB hit on
        # every single render.
        settings = db.query(UserSettings).filter(UserSettings.user_id == user.id).first()
        if not settings:
            settings = UserSettings(user_id=user.id)
            db.add(settings)
            db.flush()
        st.session_state["currency"] = settings.currency
        st.session_state["theme"] = settings.theme

    return True, "Logged in successfully."


def logout_user():
    for key in ("logged_in", "user_id", "username", "full_name", "currency", "theme"):
        st.session_state.pop(key, None)


def is_logged_in() -> bool:
    return bool(st.session_state.get("logged_in"))


def render_user_badge():
    """Small sidebar widget showing who's logged in, with a logout button."""
    with st.sidebar:
        st.markdown(
            f"""
            <div style="padding:10px 0; border-top:1px solid var(--border-color); margin-top:12px;">
                <div style="font-size:12px; color:var(--text-secondary);">Logged in as</div>
                <div style="font-size:14px; color:var(--text-primary); font-weight:600;">{st.session_state.get('full_name', '')}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("🚪 Log Out", use_container_width=True):
            logout_user()
            st.rerun()
