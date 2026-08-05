"""
app.py
------
Main entry point AND the sole place that defines page routing, titles,
and icons — using Streamlit's st.Page / st.navigation API instead of
the older "magic pages/ folder" auto-discovery.

Why the switch: the old approach required emoji IN THE FILENAME
(e.g. pages/2_📊_Dashboard.py) for icons to show in the sidebar. On
Windows, zip tools that don't correctly handle UTF-8 filenames (many
don't, by default) mangle those emoji into garbage characters on
extraction — that's the "≡ƒôè Dashboard"-style corruption. Filenames
are now plain ASCII; icons are passed as a separate `icon=` argument
that lives in this Python file's *text content*, which every tool
reads as UTF-8 correctly. Same visual result, none of the fragility.

This also gives us real access control for free: pages not passed to
st.navigation() are simply not reachable, logged in or not — so which
list we build below (logged out -> just Login; logged in -> everything
else) IS the auth gate, no per-page require_login() needed.

Run with:  streamlit run app.py
"""

import streamlit as st

import models  # noqa: F401  (import registers all tables on Base.metadata)
from database import init_db
from config import APP_NAME, APP_ICON
from utils.helper import load_css
from utils.auth import is_logged_in

st.set_page_config(page_title=APP_NAME, page_icon=APP_ICON, layout="wide")

# Create tables on first run. Cheap no-op on every subsequent run since
# create_all() only creates tables that don't already exist.
init_db()

load_css()

login_page = st.Page("pages/login.py", title="Login", icon="🔐")
dashboard_page = st.Page("pages/dashboard.py", title="Dashboard", icon="📊", default=True)
credit_cards_page = st.Page("pages/credit_cards.py", title="Credit Cards", icon="💳")
bank_accounts_page = st.Page("pages/bank_accounts.py", title="Bank Accounts", icon="🏦")
transactions_page = st.Page("pages/transactions.py", title="Transactions", icon="🔁")
reports_page = st.Page("pages/reports.py", title="Reports", icon="📑")
settings_page = st.Page("pages/settings.py", title="Settings", icon="⚙️")

if is_logged_in():
    pg = st.navigation([
        dashboard_page,
        credit_cards_page,
        bank_accounts_page,
        transactions_page,
        reports_page,
        settings_page,
    ])
else:
    pg = st.navigation([login_page])

pg.run()
