"""
config.py
---------
Central place for app-wide constants and settings.

Why a separate config module?
Hard-coding values like the DB path or app name throughout the codebase
makes it painful to change environments later (e.g. moving from SQLite
to Postgres/Supabase in production). Every other module imports from
here instead of redefining these values.
"""

import os

# ---------------------------------------------------------------------
# App metadata
# ---------------------------------------------------------------------
APP_NAME = "Personal Banking & Credit Card Manager"
APP_ICON = "💳"
APP_VERSION = "0.1.0 (Sprint 1 - Foundation)"

# ---------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
DATABASE_DIR = os.path.join(BASE_DIR, "database")
DATABASE_PATH = os.path.join(DATABASE_DIR, "banking.db")
STYLE_CSS_PATH = os.path.join(ASSETS_DIR, "style.css")

# ---------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------
# SQLite now. In production, swap this single line for a Postgres/
# Supabase connection string pulled from an environment variable.
# Because we go through SQLAlchemy everywhere, no model code changes
# when that swap happens later (Sprint 7: Cloud deployment).
DATABASE_URL = os.environ.get("DATABASE_URL", f"sqlite:///{DATABASE_PATH}")

# ---------------------------------------------------------------------
# Currency / formatting (Settings module will make this user-editable
# later in Sprint 8 — for now it's a sensible global default)
# ---------------------------------------------------------------------
DEFAULT_CURRENCY = "USD"
CURRENCY_SYMBOLS = {
    "USD": "$",
    "BDT": "৳",
    "EUR": "€",
    "GBP": "£",
    "INR": "₹",
}


def currency_symbol(code: str = DEFAULT_CURRENCY) -> str:
    return CURRENCY_SYMBOLS.get(code, code + " ")
