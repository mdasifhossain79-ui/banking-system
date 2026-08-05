"""
pages/3_🏦_Bank_Accounts.py
-----------------------------
Sprint 3: full Bank Account CRUD. Deliberately mirrors the structure
of pages/2_💳_Credit_Cards.py (same add-form/list/edit/delete pattern)
so the codebase stays predictable — once you understand one CRUD
page, you understand all of them. Transactions (Sprint 4) will follow
the same shape too.
"""

import streamlit as st

from database import get_session
from models import BankAccount
from utils.helper import (
    load_css,
    format_money,
    get_current_user_id,
)
from utils.auth import render_user_badge

load_css()
render_user_badge()

ACCOUNT_TYPES = ["Savings", "Checking", "Current", "Fixed Deposit", "Other"]
CURRENCIES = ["USD", "BDT", "EUR", "GBP", "INR"]

user_id = get_current_user_id()

st.markdown("### 🏦 Bank Accounts")
st.caption("Add, edit, and track all your bank accounts in one place.")

# -----------------------------------------------------------------
# Add New Account
# -----------------------------------------------------------------
with st.expander("➕ Add New Account", expanded=False):
    with st.form("add_account_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            bank_name = st.text_input("Bank Name *")
            account_type = st.selectbox("Account Type *", ACCOUNT_TYPES)
            account_number = st.text_input("Account Number *", placeholder="e.g. 0123456789")
        with c2:
            branch = st.text_input("Branch", placeholder="e.g. Gulshan Branch")
            current_balance = st.number_input("Current Balance *", step=100.0)
            currency = st.selectbox("Currency", CURRENCIES)

        submitted = st.form_submit_button("Save Account", use_container_width=True)

        if submitted:
            if not bank_name or not account_number:
                st.error("Bank Name and Account Number are required.")
            else:
                with get_session() as db:
                    db.add(
                        BankAccount(
                            user_id=user_id,
                            bank_name=bank_name,
                            account_type=account_type,
                            account_number=account_number,
                            branch=branch,
                            current_balance=current_balance,
                            currency=currency,
                        )
                    )
                st.success(f"{bank_name} account added.")
                st.rerun()

st.write("")

# -----------------------------------------------------------------
# Account list
# -----------------------------------------------------------------
with get_session() as db:
    accounts = (
        db.query(BankAccount)
        .filter(BankAccount.user_id == user_id)
        .order_by(BankAccount.bank_name)
        .all()
    )
    account_data = [
        {
            "id": a.id,
            "bank_name": a.bank_name,
            "account_type": a.account_type,
            "account_number": a.account_number,
            "masked": a.masked_account_number(),
            "branch": a.branch,
            "current_balance": a.current_balance,
            "currency": a.currency,
            "last_updated": a.last_updated,
        }
        for a in accounts
    ]

if not account_data:
    st.info("No bank accounts added yet. Use **+ Add New Account** above to add your first one.")
else:
    total_balance = sum(a["current_balance"] for a in account_data)
    st.markdown(
        f"""<div class="content-card">
        <div class="kpi-label">Total Balance Across All Accounts</div>
        <div class="kpi-value">{format_money(total_balance)}</div>
        </div>""",
        unsafe_allow_html=True,
    )
    st.write("")

    cols_per_row = 2
    for i in range(0, len(account_data), cols_per_row):
        row_accounts = account_data[i:i + cols_per_row]
        row_cols = st.columns(cols_per_row)
        for col, acct in zip(row_cols, row_accounts):
            with col:
                branch_line = f"<div style=\"color:var(--text-secondary); font-size:12px; margin-top:2px;\">📍 {acct['branch']}</div>" if acct["branch"] else ""
                st.markdown(
                    f"""
                    <div class="content-card">
                        <div style="display:flex; justify-content:space-between; align-items:start;">
                            <div>
                                <h4 style="margin-bottom:2px;">{acct['bank_name']} — {acct['account_type']}</h4>
                                <div style="color:var(--text-secondary); font-size:13px;">{acct['masked']}</div>
                                {branch_line}
                            </div>
                            <span class="pill pill-blue">{acct['currency']}</span>
                        </div>
                        <div style="margin-top:16px;">
                            <div class="kpi-label">Current Balance</div>
                            <div class="kpi-value" style="font-size:22px;">{format_money(acct['current_balance'], acct['currency'])}</div>
                        </div>
                        <div style="font-size:11px; color:var(--text-secondary); margin-top:10px;">
                            Last updated: {acct['last_updated']:%Y-%m-%d %H:%M}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                btn_col1, btn_col2 = st.columns(2)
                with btn_col1:
                    if st.button("✏️ Edit", key=f"edit_acc_{acct['id']}", use_container_width=True):
                        st.session_state["editing_account_id"] = acct["id"]
                        st.rerun()
                with btn_col2:
                    if st.button("🗑️ Delete", key=f"delete_acc_{acct['id']}", use_container_width=True):
                        st.session_state["deleting_account_id"] = acct["id"]
                        st.rerun()

# -----------------------------------------------------------------
# Edit form
# -----------------------------------------------------------------
editing_id = st.session_state.get("editing_account_id")
if editing_id:
    editing_acct = next((a for a in account_data if a["id"] == editing_id), None)
    if editing_acct:
        st.markdown("---")
        st.markdown(f"#### ✏️ Edit: {editing_acct['bank_name']} — {editing_acct['account_type']}")
        with st.form("edit_account_form"):
            c1, c2 = st.columns(2)
            with c1:
                e_bank_name = st.text_input("Bank Name *", value=editing_acct["bank_name"])
                e_account_type = st.selectbox(
                    "Account Type *", ACCOUNT_TYPES,
                    index=ACCOUNT_TYPES.index(editing_acct["account_type"]) if editing_acct["account_type"] in ACCOUNT_TYPES else 0,
                )
                e_account_number = st.text_input("Account Number *", value=editing_acct["account_number"])
            with c2:
                e_branch = st.text_input("Branch", value=editing_acct["branch"] or "")
                e_current_balance = st.number_input("Current Balance *", step=100.0, value=float(editing_acct["current_balance"]))
                e_currency = st.selectbox(
                    "Currency", CURRENCIES,
                    index=CURRENCIES.index(editing_acct["currency"]) if editing_acct["currency"] in CURRENCIES else 0,
                )

            save_col, cancel_col = st.columns(2)
            with save_col:
                save_clicked = st.form_submit_button("💾 Save Changes", use_container_width=True)
            with cancel_col:
                cancel_clicked = st.form_submit_button("Cancel", use_container_width=True)

            if save_clicked:
                with get_session() as db:
                    acct_obj = db.get(BankAccount, editing_id)
                    acct_obj.bank_name = e_bank_name
                    acct_obj.account_type = e_account_type
                    acct_obj.account_number = e_account_number
                    acct_obj.branch = e_branch
                    acct_obj.current_balance = e_current_balance
                    acct_obj.currency = e_currency
                st.session_state["editing_account_id"] = None
                st.success("Account updated.")
                st.rerun()

            if cancel_clicked:
                st.session_state["editing_account_id"] = None
                st.rerun()

# -----------------------------------------------------------------
# Delete confirmation
# -----------------------------------------------------------------
deleting_id = st.session_state.get("deleting_account_id")
if deleting_id:
    deleting_acct = next((a for a in account_data if a["id"] == deleting_id), None)
    if deleting_acct:
        st.markdown("---")
        st.warning(
            f"⚠️ Delete **{deleting_acct['bank_name']} — {deleting_acct['account_type']}** "
            f"({deleting_acct['masked']})? This also deletes its transaction history. "
            "This cannot be undone."
        )
        confirm_col, cancel_col = st.columns(2)
        with confirm_col:
            if st.button("🗑️ Yes, delete permanently", use_container_width=True, key="confirm_delete_acc"):
                with get_session() as db:
                    acct_obj = db.get(BankAccount, deleting_id)
                    if acct_obj:
                        db.delete(acct_obj)
                st.session_state["deleting_account_id"] = None
                st.success("Account deleted.")
                st.rerun()
        with cancel_col:
            if st.button("Cancel", use_container_width=True, key="cancel_delete_acc"):
                st.session_state["deleting_account_id"] = None
                st.rerun()
