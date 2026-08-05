"""
pages/settings.py
------------------
Sprint 8: Settings.

  1. Preferences — currency, dark/light theme
  2. Notifications — due-date reminders, low-balance alerts
  3. Account — update full name / email
  4. Backup & Restore — download the SQLite file, or replace it
     with a previously downloaded backup

Preferences write to both the database (UserSettings) and
st.session_state, since session_state is what load_css()/format_money()
actually read on every page render — writing only to the DB would mean
the change doesn't visibly apply until the next login.
"""

import os

import streamlit as st

from database import get_session, engine
from models import User, UserSettings
from utils.helper import load_css, get_current_user_id
from utils.auth import render_user_badge
from config import DATABASE_PATH, CURRENCY_SYMBOLS

load_css()
render_user_badge()

user_id = get_current_user_id()

st.markdown("### ⚙️ Settings")
st.caption("Manage your currency, theme, notifications, account details, and backups.")

with get_session() as db:
    settings = db.query(UserSettings).filter(UserSettings.user_id == user_id).first()
    if not settings:
        # Defensive fallback: normally login_user() already creates this
        # row on first login (see utils/auth.py), but a restored backup
        # from an older version, or a manually edited database, could
        # still leave a user without one. Create it here rather than
        # crashing the whole page.
        settings = UserSettings(user_id=user_id)
        db.add(settings)
        db.flush()
    user = db.get(User, user_id)
    current = {
        "currency": settings.currency,
        "theme": settings.theme,
        "notify_due_dates": settings.notify_due_dates,
        "notify_low_balance": settings.notify_low_balance,
        "low_balance_threshold": settings.low_balance_threshold,
        "full_name": user.full_name or "",
        "email": user.email,
        "username": user.username,
    }

CURRENCIES = list(CURRENCY_SYMBOLS.keys())

# -----------------------------------------------------------------
# Preferences
# -----------------------------------------------------------------
st.markdown('<div class="content-card"><h4>🎨 Preferences</h4>', unsafe_allow_html=True)
with st.form("preferences_form"):
    c1, c2 = st.columns(2)
    with c1:
        currency = st.selectbox(
            "Currency", CURRENCIES,
            index=CURRENCIES.index(current["currency"]) if current["currency"] in CURRENCIES else 0,
        )
    with c2:
        theme = st.radio("Theme", ["dark", "light"], index=0 if current["theme"] == "dark" else 1,
                          horizontal=True, format_func=lambda t: "🌙 Dark" if t == "dark" else "☀️ Light")

    if st.form_submit_button("💾 Save Preferences", use_container_width=True):
        with get_session() as db:
            s = db.query(UserSettings).filter(UserSettings.user_id == user_id).first()
            s.currency = currency
            s.theme = theme
        st.session_state["currency"] = currency
        st.session_state["theme"] = theme
        st.success("Preferences saved.")
        st.rerun()
st.markdown("</div>", unsafe_allow_html=True)

# -----------------------------------------------------------------
# Notifications
# -----------------------------------------------------------------
st.markdown('<div class="content-card"><h4>🔔 Notifications</h4>', unsafe_allow_html=True)
with st.form("notifications_form"):
    notify_due = st.checkbox("Remind me about upcoming credit card due dates", value=current["notify_due_dates"])
    notify_low = st.checkbox("Alert me when a bank account balance runs low", value=current["notify_low_balance"])
    low_threshold = st.number_input(
        "Low balance threshold", min_value=0, step=10,
        value=int(current["low_balance_threshold"]), disabled=not notify_low,
        help="You'll be alerted when an account's balance drops below this amount.",
    )

    if st.form_submit_button("💾 Save Notification Settings", use_container_width=True):
        with get_session() as db:
            s = db.query(UserSettings).filter(UserSettings.user_id == user_id).first()
            s.notify_due_dates = notify_due
            s.notify_low_balance = notify_low
            s.low_balance_threshold = int(low_threshold)
        st.success("Notification settings saved.")
        st.rerun()
st.markdown("</div>", unsafe_allow_html=True)

# -----------------------------------------------------------------
# Account
# -----------------------------------------------------------------
st.markdown('<div class="content-card"><h4>👤 Account</h4>', unsafe_allow_html=True)
st.caption(f"Username: **{current['username']}** (usernames can't be changed)")
with st.form("account_form"):
    full_name = st.text_input("Full Name", value=current["full_name"])
    email = st.text_input("Email", value=current["email"])

    if st.form_submit_button("💾 Save Account Details", use_container_width=True):
        email_taken = False
        with get_session() as db:
            existing = db.query(User).filter(User.email == email, User.id != user_id).first()
            if existing:
                email_taken = True
            else:
                u = db.get(User, user_id)
                u.full_name = full_name
                u.email = email

        # st.rerun() raises a control-flow exception internally — if it
        # were called INSIDE the `with get_session()` block above, our
        # session wrapper's `except Exception: rollback()` would catch
        # that too and silently undo the save. Keeping it out here,
        # after the block has already committed, avoids that trap.
        if email_taken:
            st.error("That email is already used by another account.")
        else:
            st.session_state["full_name"] = full_name or current["username"]
            st.success("Account details updated.")
            st.rerun()
st.markdown("</div>", unsafe_allow_html=True)

# -----------------------------------------------------------------
# Backup & Restore
# -----------------------------------------------------------------
st.markdown('<div class="content-card"><h4>💾 Backup & Restore</h4>', unsafe_allow_html=True)
st.caption(
    "Backs up the ENTIRE database file (every user's data), since this app uses a single "
    "shared SQLite file. Restoring replaces that file completely."
)

backup_col, restore_col = st.columns(2)

with backup_col:
    st.markdown("**Download Backup**")
    if os.path.exists(DATABASE_PATH):
        with open(DATABASE_PATH, "rb") as f:
            db_bytes = f.read()
        st.download_button(
            "⬇️ Download banking.db",
            data=db_bytes,
            file_name="banking_backup.db",
            mime="application/octet-stream",
            use_container_width=True,
        )
    else:
        st.caption("No database file found yet.")

with restore_col:
    st.markdown("**Restore from Backup**")
    uploaded_db = st.file_uploader("Choose a .db file", type=["db"], key="restore_uploader")
    if uploaded_db is not None:
        st.warning(
            "⚠️ This will **overwrite the entire current database** for all users. "
            "This cannot be undone."
        )
        if st.button("⚠️ Confirm Restore", use_container_width=True):
            with open(DATABASE_PATH, "wb") as f:
                f.write(uploaded_db.getbuffer())
            # Force SQLAlchemy to drop any pooled connections referencing
            # the old file, so the next query reads the restored data.
            engine.dispose()
            st.success("Database restored. Please log out and log back in.")
st.markdown("</div>", unsafe_allow_html=True)
