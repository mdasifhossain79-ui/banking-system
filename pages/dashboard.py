"""
pages/1_📊_Dashboard.py
------------------------
Sprint 5: the full Dashboard — KPI cards (from Sprint 1) now joined by
a bank balance chart, a credit utilization chart, a recent transactions
feed, and an upcoming due dates panel. This is the page that ties
together everything built in Sprints 2-4.
"""

import calendar
from datetime import datetime, timedelta

import streamlit as st
from sqlalchemy import func

from database import get_session
from models import BankAccount, CreditCard, Transaction, Category
from utils.helper import load_css, format_money, get_current_user_id, status_pill, status_kind
from utils.auth import render_user_badge
from utils.charts import bank_balance_chart, credit_utilization_chart, cash_flow_chart

load_css()
render_user_badge()

user_id = get_current_user_id()

st.markdown("### 📊 Dashboard")
st.caption("Overview of your accounts, cards, and cash flow.")

# -----------------------------------------------------------------
# Pull everything we need in one session, converting to plain dicts
# so it's safe to use after the session closes.
# -----------------------------------------------------------------
today = datetime.today()
month_start = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

with get_session() as db:
    accounts = db.query(BankAccount).filter(BankAccount.user_id == user_id).all()
    account_data = [{"bank_name": a.bank_name, "account_type": a.account_type,
                      "current_balance": a.current_balance} for a in accounts]

    cards = db.query(CreditCard).filter(CreditCard.user_id == user_id).all()
    card_data = [{"bank_name": c.bank_name, "card_type": c.card_type,
                  "utilization_pct": c.utilization_pct, "current_due": c.current_due,
                  "credit_limit": c.credit_limit, "due_date": c.due_date,
                  "status": c.status} for c in cards]

    total_bank_balance = sum(a["current_balance"] for a in account_data)
    total_credit_limit = sum(c["credit_limit"] for c in card_data)
    total_credit_due = sum(c["current_due"] for c in card_data)

    monthly_income = (
        db.query(func.coalesce(func.sum(Transaction.amount), 0.0))
        .filter(Transaction.user_id == user_id, Transaction.txn_type == "credit", Transaction.date >= month_start)
        .scalar()
    )
    monthly_expense = (
        db.query(func.coalesce(func.sum(Transaction.amount), 0.0))
        .filter(Transaction.user_id == user_id, Transaction.txn_type == "debit", Transaction.date >= month_start)
        .scalar()
    )

    # Last 6 months of income/expense for the cash flow chart.
    six_months_ago = (month_start - timedelta(days=180)).replace(day=1)
    txns_6mo = (
        db.query(Transaction)
        .filter(Transaction.user_id == user_id, Transaction.date >= six_months_ago)
        .all()
    )

    # Recent transactions (last 8), with category name resolved.
    recent_txns_raw = (
        db.query(Transaction)
        .filter(Transaction.user_id == user_id)
        .order_by(Transaction.date.desc())
        .limit(8)
        .all()
    )
    categories = {c.id: c for c in db.query(Category).all()}
    recent_txns = [{
        "date": t.date, "type": t.txn_type, "amount": t.amount,
        "category": f"{categories[t.category_id].icon or ''} {categories[t.category_id].name}".strip()
                     if t.category_id in categories else "Uncategorized",
        "remarks": t.remarks,
    } for t in recent_txns_raw]

    # Build monthly buckets for cash flow chart.
    monthly_buckets = {}
    for t in txns_6mo:
        key = t.date.strftime("%Y-%m")
        bucket = monthly_buckets.setdefault(key, {"income": 0.0, "expense": 0.0})
        if t.txn_type == "credit":
            bucket["income"] += t.amount
        else:
            bucket["expense"] += t.amount
    monthly_data = [
        {"month": k, "income": v["income"], "expense": v["expense"]}
        for k, v in sorted(monthly_buckets.items())
    ]

net_worth = total_bank_balance - total_credit_due
utilization = round((total_credit_due / total_credit_limit) * 100, 1) if total_credit_limit else 0.0

# -----------------------------------------------------------------
# KPI cards
# -----------------------------------------------------------------
kpi_cols = st.columns(5)
kpi_values = [
    ("Total Bank Balance", format_money(total_bank_balance)),
    ("Total Credit Limit", format_money(total_credit_limit)),
    ("Total Credit Due", format_money(total_credit_due)),
    ("Net Worth", format_money(net_worth)),
    ("Credit Utilization", f"{utilization}%"),
]
for col, (label, value) in zip(kpi_cols, kpi_values):
    col.markdown(
        f'<div class="kpi-card"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div></div>',
        unsafe_allow_html=True,
    )

st.write("")
income_col, expense_col = st.columns(2)
with income_col:
    st.markdown(
        f'<div class="content-card"><h4>💵 This Month\'s Income</h4>'
        f'<div class="kpi-value">{format_money(monthly_income)}</div></div>',
        unsafe_allow_html=True,
    )
with expense_col:
    st.markdown(
        f'<div class="content-card"><h4>💸 This Month\'s Expense</h4>'
        f'<div class="kpi-value">{format_money(monthly_expense)}</div></div>',
        unsafe_allow_html=True,
    )

st.write("")

# -----------------------------------------------------------------
# Charts
# -----------------------------------------------------------------
chart_col1, chart_col2 = st.columns(2)
with chart_col1:
    st.markdown('<div class="content-card"><h4>🏦 Bank Balance by Account</h4>', unsafe_allow_html=True)
    fig = bank_balance_chart(account_data)
    if fig:
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    else:
        st.caption("Add a bank account to see this chart.")
    st.markdown("</div>", unsafe_allow_html=True)

with chart_col2:
    st.markdown('<div class="content-card"><h4>💳 Credit Utilization by Card</h4>', unsafe_allow_html=True)
    fig = credit_utilization_chart(card_data)
    if fig:
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    else:
        st.caption("Add a credit card to see this chart.")
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown('<div class="content-card"><h4>📈 Cash Flow (Last 6 Months)</h4>', unsafe_allow_html=True)
fig = cash_flow_chart(monthly_data)
if fig:
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
else:
    st.caption("Add some transactions to see your cash flow trend.")
st.markdown("</div>", unsafe_allow_html=True)

st.write("")

# -----------------------------------------------------------------
# Recent transactions + upcoming due dates, side by side
# -----------------------------------------------------------------
bottom_col1, bottom_col2 = st.columns(2)

with bottom_col1:
    st.markdown('<div class="content-card"><h4>🧾 Recent Transactions</h4>', unsafe_allow_html=True)
    if not recent_txns:
        st.caption("No transactions yet.")
    else:
        for t in recent_txns:
            sign = "+" if t["type"] == "credit" else "-"
            color = "var(--accent-green)" if t["type"] == "credit" else "var(--accent-red)"
            st.markdown(
                f"""
                <div style="display:flex; justify-content:space-between; padding:6px 0; border-bottom:1px solid var(--border-color);">
                    <div>
                        <div style="font-size:13px; color:var(--text-primary);">{t['category']}</div>
                        <div style="font-size:11px; color:var(--text-secondary);">{t['date']:%Y-%m-%d %H:%M}</div>
                    </div>
                    <div style="color:{color}; font-weight:600;">{sign}{format_money(t['amount'])}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    st.markdown("</div>", unsafe_allow_html=True)

with bottom_col2:
    st.markdown('<div class="content-card"><h4>📆 Upcoming Due Dates</h4>', unsafe_allow_html=True)
    active_cards_with_due = [c for c in card_data if c["status"] == "Active" and c["due_date"] and c["current_due"] > 0]
    if not active_cards_with_due:
        st.caption("No upcoming credit card dues. 🎉")
    else:
        today_day = today.day
        _, days_in_month = calendar.monthrange(today.year, today.month)

        def days_until(due_day):
            if due_day >= today_day:
                return due_day - today_day
            # Due date already passed this month -> falls next month.
            return (days_in_month - today_day) + due_day

        sortable = sorted(active_cards_with_due, key=lambda c: days_until(c["due_date"]))
        for c in sortable:
            d_until = days_until(c["due_date"])
            urgency = "red" if d_until <= 3 else "yellow" if d_until <= 7 else "blue"
            st.markdown(
                f"""
                <div style="display:flex; justify-content:space-between; align-items:center; padding:6px 0; border-bottom:1px solid var(--border-color);">
                    <div>
                        <div style="font-size:13px; color:var(--text-primary);">{c['bank_name']} — {c['card_type']}</div>
                        <div style="font-size:11px; color:var(--text-secondary);">Due: {format_money(c['current_due'])}</div>
                    </div>
                    {status_pill(f"in {d_until}d" if d_until > 0 else "today", urgency)}
                </div>
                """,
                unsafe_allow_html=True,
            )
    st.markdown("</div>", unsafe_allow_html=True)
