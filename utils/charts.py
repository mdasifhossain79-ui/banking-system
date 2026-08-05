"""
utils/charts.py
----------------
Reusable Plotly chart builders, all pre-themed to match the dark
fintech look in assets/style.css (same background/text/accent colors)
so charts don't look like they were dropped in from a different app.
Kept separate from pages/ so the Dashboard, and later Reports
(Sprint 6), can both reuse the exact same chart functions.
"""

import plotly.graph_objects as go

# Mirrors the CSS variables in assets/style.css. Plotly can't read CSS
# variables directly, so these are duplicated here intentionally —
# if you change the theme colors in style.css, update these too.
BG_CARD = "#1c1f2b"
TEXT_PRIMARY = "#f5f6fa"
TEXT_SECONDARY = "#9098ab"
ACCENT_BLUE = "#4f7cff"
ACCENT_GREEN = "#2ecc84"
ACCENT_RED = "#ff5c5c"
ACCENT_YELLOW = "#ffb84f"


def _base_layout(fig, height=280, show_legend=False):
    fig.update_layout(
        paper_bgcolor=BG_CARD,
        plot_bgcolor=BG_CARD,
        font=dict(color=TEXT_SECONDARY, size=12),
        margin=dict(l=10, r=10, t=10, b=10),
        height=height,
        showlegend=show_legend,
        legend=dict(font=dict(color=TEXT_SECONDARY)),
    )
    fig.update_xaxes(gridcolor="#2a2e3d", zerolinecolor="#2a2e3d")
    fig.update_yaxes(gridcolor="#2a2e3d", zerolinecolor="#2a2e3d")
    return fig


def bank_balance_chart(accounts: list[dict]):
    """Horizontal bar chart of balance per bank account."""
    if not accounts:
        return None
    names = [f"{a['bank_name']} ({a['account_type']})" for a in accounts]
    balances = [a["current_balance"] for a in accounts]

    fig = go.Figure(go.Bar(
        x=balances,
        y=names,
        orientation="h",
        marker_color=ACCENT_BLUE,
        text=[f"${b:,.0f}" for b in balances],
        textposition="outside",
        textfont=dict(color=TEXT_PRIMARY),
    ))
    return _base_layout(fig, height=max(180, 60 * len(accounts)))


def credit_utilization_chart(cards: list[dict]):
    """Horizontal bar chart of utilization % per card, color-coded by risk."""
    if not cards:
        return None
    names = [f"{c['bank_name']} ({c['card_type']})" for c in cards]
    utilization = [c["utilization_pct"] for c in cards]
    colors = [
        ACCENT_GREEN if u < 30 else ACCENT_YELLOW if u < 70 else ACCENT_RED
        for u in utilization
    ]

    fig = go.Figure(go.Bar(
        x=utilization,
        y=names,
        orientation="h",
        marker_color=colors,
        text=[f"{u}%" for u in utilization],
        textposition="outside",
        textfont=dict(color=TEXT_PRIMARY),
    ))
    fig.update_xaxes(range=[0, 100])
    return _base_layout(fig, height=max(180, 60 * len(cards)))


def cash_flow_chart(monthly_data: list[dict]):
    """
    Grouped bar chart of income vs. expense per month.
    monthly_data: [{"month": "2026-06", "income": 4000, "expense": 2500}, ...]
    """
    if not monthly_data:
        return None
    months = [m["month"] for m in monthly_data]
    income = [m["income"] for m in monthly_data]
    expense = [m["expense"] for m in monthly_data]

    fig = go.Figure()
    fig.add_trace(go.Bar(x=months, y=income, name="Income", marker_color=ACCENT_GREEN))
    fig.add_trace(go.Bar(x=months, y=expense, name="Expense", marker_color=ACCENT_RED))
    fig.update_layout(barmode="group")
    return _base_layout(fig, height=280, show_legend=True)


def category_pie_chart(category_totals: dict):
    """
    Donut chart of totals per category, e.g. expense-by-category on
    the Reports page. category_totals: {"🍔 Food": 120.5, "🚗 Transport": 40.0}
    """
    if not category_totals:
        return None
    fig = go.Figure(go.Pie(
        labels=list(category_totals.keys()),
        values=list(category_totals.values()),
        hole=0.45,
        marker=dict(colors=["#4f7cff", "#2ecc84", "#ff5c5c", "#ffb84f", "#9b6bff", "#00c2d1", "#ff8fb1", "#c9d1e0"]),
        textfont=dict(color=TEXT_PRIMARY),
    ))
    return _base_layout(fig, height=340, show_legend=True)
