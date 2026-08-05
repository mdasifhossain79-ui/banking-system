"""
utils/helper.py
----------------
Small, dependency-free helper functions shared across pages. Kept
separate from utils/charts.py and utils/export.py (added in later
sprints) so each utils file has a single, obvious responsibility.
"""

import streamlit as st

from config import STYLE_CSS_PATH, currency_symbol


def get_current_user_id() -> int:
    """
    Returns the currently logged-in user's ID from session state.

    Sprint 1-6 used a hard-coded "demo_user" here as a stand-in until
    real auth existed. Now that Sprint 7 has added login, this reads
    the actual logged-in session instead. Every protected page calls
    require_login() (see utils/auth.py) before this is ever reached,
    so user_id is guaranteed to be present.
    """
    return st.session_state["user_id"]


LIGHT_THEME_OVERRIDE = """
:root {
    --bg-primary: #f5f6fa;
    --bg-secondary: #ffffff;
    --bg-card: #ffffff;
    --border-color: #e2e5ec;
    --text-primary: #1a1d29;
    --text-secondary: #5b6272;
    --accent-blue: #3b63e0;
    --accent-green: #1b9d68;
    --accent-red: #d63c3c;
    --accent-yellow: #c47f16;
}
"""


def load_css():
    """
    Injects assets/style.css into the page, then layers a light-theme
    override on top if the logged-in user has chosen "light" (see
    Settings, Sprint 8). CSS variables in a later <style> block simply
    win over the same-specificity :root rules in style.css, so this
    doesn't require duplicating every single rule — only the palette.
    """
    try:
        with open(STYLE_CSS_PATH) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        st.warning("style.css not found — using default Streamlit theme.")

    if st.session_state.get("theme") == "light":
        st.markdown(f"<style>{LIGHT_THEME_OVERRIDE}</style>", unsafe_allow_html=True)


def format_money(amount: float, currency: str = None) -> str:
    """
    Consistent money formatting across the whole app, e.g. '$1,234.56'.
    If no currency is passed, uses the logged-in user's preferred
    currency (set in Settings, Sprint 8) — falling back to the app
    default if they're not logged in yet or haven't set one.
    """
    if currency is None:
        currency = st.session_state.get("currency", "USD")
    symbol = currency_symbol(currency)
    sign = "-" if amount < 0 else ""
    return f"{sign}{symbol}{abs(amount):,.2f}"


def kpi_card(label: str, value: str, delta: str = None, delta_positive: bool = True) -> str:
    """
    Returns the HTML string for a single KPI card. Kept as a function
    that returns HTML (rather than st.metric) because st.metric can't
    be restyled to match the dark fintech theme as precisely.
    """
    delta_html = ""
    if delta:
        cls = "kpi-delta-up" if delta_positive else "kpi-delta-down"
        arrow = "▲" if delta_positive else "▼"
        delta_html = f'<div class="{cls}">{arrow} {delta}</div>'

    return f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        {delta_html}
    </div>
    """


def status_pill(text: str, kind: str = "blue") -> str:
    """kind: 'green' | 'red' | 'yellow' | 'blue'"""
    return f'<span class="pill pill-{kind}">{text}</span>'


def utilization_bar(pct: float) -> str:
    """
    Returns HTML for a thin colored progress bar. Color shifts from
    green -> yellow -> red as utilization climbs, since that's the
    standard visual convention for credit utilization (under 30% is
    considered healthy, over 70% starts to hurt credit scores).
    """
    pct_clamped = max(0.0, min(pct, 100.0))
    if pct_clamped < 30:
        color = "var(--accent-green)"
    elif pct_clamped < 70:
        color = "var(--accent-yellow)"
    else:
        color = "var(--accent-red)"

    return f"""
    <div style="background:var(--bg-secondary); border-radius:6px; height:8px; width:100%; overflow:hidden;">
        <div style="background:{color}; width:{pct_clamped}%; height:100%; border-radius:6px;"></div>
    </div>
    """


def status_kind(status: str) -> str:
    """Maps a card/account status string to a pill color kind."""
    return {
        "Active": "green",
        "Blocked": "red",
        "Closed": "yellow",
    }.get(status, "blue")


DEFAULT_EXPENSE_CATEGORIES = [
    ("Food & Dining", "🍔"), ("Groceries", "🛒"), ("Transport", "🚗"),
    ("Shopping", "🛍️"), ("Bills & Utilities", "💡"), ("Entertainment", "🎬"),
    ("Health", "🏥"), ("Education", "📚"), ("Rent", "🏠"), ("Other Expense", "📦"),
]
DEFAULT_INCOME_CATEGORIES = [
    ("Salary", "💼"), ("Business", "📈"), ("Interest", "🏦"),
    ("Gift", "🎁"), ("Other Income", "💰"),
]


def ensure_default_categories():
    """
    Seeds a starter set of categories on first run so the Transactions
    page isn't a blank dropdown. Idempotent — safe to call every page
    load, since it only inserts categories that don't already exist
    (matched by name).
    """
    from database import get_session
    from models import Category

    with get_session() as db:
        existing = {c.name for c in db.query(Category).all()}
        for name, icon in DEFAULT_EXPENSE_CATEGORIES:
            if name not in existing:
                db.add(Category(name=name, kind="expense", icon=icon))
        for name, icon in DEFAULT_INCOME_CATEGORIES:
            if name not in existing:
                db.add(Category(name=name, kind="income", icon=icon))
