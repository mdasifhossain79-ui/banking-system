"""
pages/5_📑_Reports.py
-----------------------
Sprint 6: Reports & Exports.

  1. Date range picker with quick presets (Today / This Week / This
     Month / This Year / Custom)
  2. Summary KPIs for the selected period
  3. Bank-wise and Card-wise breakdown tables
  4. Category breakdown chart
  5. Export the period's transactions to Excel or PDF
"""

from datetime import datetime, timedelta

import streamlit as st

from database import get_session
from models import Transaction, Category, BankAccount, CreditCard
from utils.helper import load_css, format_money, get_current_user_id
from utils.auth import render_user_badge
from utils.export import export_transactions_to_excel, export_transactions_to_pdf
from utils.charts import category_pie_chart

load_css()
render_user_badge()

user_id = get_current_user_id()

st.markdown("### 📑 Reports")
st.caption("Breakdown of your finances for any period, exportable to Excel or PDF.")

# -----------------------------------------------------------------
# Date range selection
# -----------------------------------------------------------------
today = datetime.today()
preset = st.radio(
    "Period", ["Today", "This Week", "This Month", "This Year", "Custom"],
    horizontal=True,
)

if preset == "Today":
    start_date = today.replace(hour=0, minute=0, second=0, microsecond=0)
    end_date = today
elif preset == "This Week":
    start_date = (today - timedelta(days=today.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    end_date = today
elif preset == "This Month":
    start_date = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    end_date = today
elif preset == "This Year":
    start_date = today.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
    end_date = today
else:
    c1, c2 = st.columns(2)
    with c1:
        custom_start = st.date_input("From", value=today.replace(day=1))
    with c2:
        custom_end = st.date_input("To", value=today)
    start_date = datetime.combine(custom_start, datetime.min.time())
    end_date = datetime.combine(custom_end, datetime.max.time())

st.write("")

# -----------------------------------------------------------------
# Load data for the period
# -----------------------------------------------------------------
with get_session() as db:
    txns = (
        db.query(Transaction)
        .filter(Transaction.user_id == user_id, Transaction.date >= start_date, Transaction.date <= end_date)
        .order_by(Transaction.date.desc())
        .all()
    )
    categories = {c.id: c for c in db.query(Category).all()}
    accounts = {a.id: a for a in db.query(BankAccount).filter(BankAccount.user_id == user_id).all()}
    cards = {c.id: c for c in db.query(CreditCard).filter(CreditCard.user_id == user_id).all()}

    txn_data = []
    for t in txns:
        cat = categories.get(t.category_id)
        source = "—"
        if t.bank_account_id and t.bank_account_id in accounts:
            source = accounts[t.bank_account_id].bank_name
        elif t.credit_card_id and t.credit_card_id in cards:
            source = cards[t.credit_card_id].bank_name
        txn_data.append({
            "date": t.date,
            "category": f"{cat.icon or ''} {cat.name}".strip() if cat else "Uncategorized",
            "type": t.txn_type,
            "amount": t.amount,
            "payment_method": t.payment_method,
            "source": source,
            "remarks": t.remarks,
        })

    bank_wise = [
        {"bank_name": a.bank_name, "account_type": a.account_type, "balance": a.current_balance}
        for a in accounts.values()
    ]
    card_wise = [
        {"bank_name": c.bank_name, "card_type": c.card_type, "due": c.current_due,
         "limit": c.credit_limit, "utilization": c.utilization_pct}
        for c in cards.values()
    ]

total_income = sum(t["amount"] for t in txn_data if t["type"] == "credit")
total_expense = sum(t["amount"] for t in txn_data if t["type"] == "debit")
net = total_income - total_expense
summary = {"total_income": total_income, "total_expense": total_expense, "net": net}

# -----------------------------------------------------------------
# Summary KPIs
# -----------------------------------------------------------------
kpi_cols = st.columns(3)
kpi_cols[0].markdown(
    f'<div class="kpi-card"><div class="kpi-label">Total Income</div>'
    f'<div class="kpi-value" style="color:var(--accent-green);">{format_money(total_income)}</div></div>',
    unsafe_allow_html=True,
)
kpi_cols[1].markdown(
    f'<div class="kpi-card"><div class="kpi-label">Total Expense</div>'
    f'<div class="kpi-value" style="color:var(--accent-red);">{format_money(total_expense)}</div></div>',
    unsafe_allow_html=True,
)
kpi_cols[2].markdown(
    f'<div class="kpi-card"><div class="kpi-label">Net</div><div class="kpi-value">{format_money(net)}</div></div>',
    unsafe_allow_html=True,
)

st.write("")

# -----------------------------------------------------------------
# Bank-wise / Card-wise breakdown
# -----------------------------------------------------------------
b_col, c_col = st.columns(2)
with b_col:
    st.markdown('<div class="content-card"><h4>🏦 Bank-wise Balances</h4>', unsafe_allow_html=True)
    if not bank_wise:
        st.caption("No bank accounts yet.")
    else:
        for b in bank_wise:
            st.markdown(
                f'<div style="display:flex; justify-content:space-between; padding:5px 0; '
                f'border-bottom:1px solid var(--border-color); font-size:13px;">'
                f'<span>{b["bank_name"]} ({b["account_type"]})</span>'
                f'<span style="font-weight:600;">{format_money(b["balance"])}</span></div>',
                unsafe_allow_html=True,
            )
    st.markdown("</div>", unsafe_allow_html=True)

with c_col:
    st.markdown('<div class="content-card"><h4>💳 Card-wise Dues</h4>', unsafe_allow_html=True)
    if not card_wise:
        st.caption("No credit cards yet.")
    else:
        for c in card_wise:
            st.markdown(
                f'<div style="display:flex; justify-content:space-between; padding:5px 0; '
                f'border-bottom:1px solid var(--border-color); font-size:13px;">'
                f'<span>{c["bank_name"]} ({c["card_type"]})</span>'
                f'<span style="font-weight:600; color:var(--accent-red);">{format_money(c["due"])} '
                f'<span style="color:var(--text-secondary); font-weight:400;">/ {format_money(c["limit"])}</span></span></div>',
                unsafe_allow_html=True,
            )
    st.markdown("</div>", unsafe_allow_html=True)

# -----------------------------------------------------------------
# Category breakdown chart (expenses only — the classic "where did
# my money go" pie chart)
# -----------------------------------------------------------------
st.markdown('<div class="content-card"><h4>🥧 Expense Breakdown by Category</h4>', unsafe_allow_html=True)
expense_by_cat = {}
for t in txn_data:
    if t["type"] == "debit":
        expense_by_cat[t["category"]] = expense_by_cat.get(t["category"], 0) + t["amount"]

if not expense_by_cat:
    st.caption("No expenses in this period.")
else:
    fig = category_pie_chart(expense_by_cat)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
st.markdown("</div>", unsafe_allow_html=True)

st.write("")

# -----------------------------------------------------------------
# Export buttons
# -----------------------------------------------------------------
st.markdown('<div class="content-card"><h4>⬇️ Export This Report</h4>', unsafe_allow_html=True)
if not txn_data:
    st.caption("No transactions in this period to export.")
else:
    exp_col1, exp_col2 = st.columns(2)
    report_title = f"Transaction Report — {preset} ({start_date:%Y-%m-%d} to {end_date:%Y-%m-%d})"

    with exp_col1:
        excel_bytes = export_transactions_to_excel(txn_data, summary, title=report_title)
        st.download_button(
            "📊 Download as Excel",
            data=excel_bytes,
            file_name=f"transaction_report_{start_date:%Y%m%d}_{end_date:%Y%m%d}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
    with exp_col2:
        pdf_bytes = export_transactions_to_pdf(txn_data, summary, title=report_title)
        st.download_button(
            "📄 Download as PDF",
            data=pdf_bytes,
            file_name=f"transaction_report_{start_date:%Y%m%d}_{end_date:%Y%m%d}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
st.markdown("</div>", unsafe_allow_html=True)
