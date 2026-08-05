"""
pages/4_🔁_Transactions.py
----------------------------
Sprint 4: Transactions — the module that ties Credit Cards and Bank
Accounts together. Every transaction can optionally link to ONE bank
account OR ONE credit card, and adding/editing/deleting a transaction
automatically keeps that account's balance (or card's current due) in
sync via utils/ledger.py.

Layout:
  1. "+ Add Transaction" form
  2. Filters (type, category, source) above a transaction table
  3. Edit / Delete per row, both correctly reversing the old ledger
     effect before applying the new one (see utils/ledger.py)
"""

import os
import uuid
from datetime import datetime, date, time

import streamlit as st

from database import get_session
from models import Transaction, Category, BankAccount, CreditCard
from utils.helper import load_css, format_money, get_current_user_id, ensure_default_categories
from utils.auth import render_user_badge
from utils.ledger import apply_transaction_effect
from config import ASSETS_DIR

load_css()
render_user_badge()

UPLOAD_DIR = os.path.join(ASSETS_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

user_id = get_current_user_id()
ensure_default_categories()

st.markdown("### 🔁 Transactions")
st.caption("Every transaction here automatically updates the linked account balance or card due.")

# -----------------------------------------------------------------
# Load reference data needed by the forms (categories, accounts, cards)
# -----------------------------------------------------------------
with get_session() as db:
    categories = db.query(Category).order_by(Category.kind, Category.name).all()
    category_lookup = {c.id: c for c in categories}
    accounts = db.query(BankAccount).filter(BankAccount.user_id == user_id).all()
    account_options = {f"🏦 {a.bank_name} ({a.masked_account_number()})": a.id for a in accounts}
    cards = db.query(CreditCard).filter(CreditCard.user_id == user_id).all()
    card_options = {f"💳 {c.bank_name} ({c.masked_card_number()})": c.id for c in cards}

# -----------------------------------------------------------------
# Add Transaction
# -----------------------------------------------------------------
with st.expander("➕ Add Transaction", expanded=False):
    txn_type = st.radio("Type", ["debit", "credit"], horizontal=True,
                         format_func=lambda x: "💸 Debit (money out)" if x == "debit" else "💵 Credit (money in)",
                         key="add_txn_type")

    kind = "expense" if txn_type == "debit" else "income"
    matching_categories = [c for c in categories if c.kind == kind]
    category_names = [f"{c.icon or ''} {c.name}".strip() for c in matching_categories]

    with st.form("add_transaction_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            txn_date = st.date_input("Date *", value=date.today())
            txn_time = st.time_input("Time *", value=datetime.now().time())
        with c2:
            amount = st.number_input("Amount *", min_value=0.01, step=10.0)
            payment_method = st.selectbox(
                "Payment Method", ["Cash", "Bank Transfer", "Credit Card", "Debit Card", "Mobile Wallet", "Other"]
            )
        with c3:
            category_choice = st.selectbox("Category", category_names) if category_names else None
            source_choice = st.selectbox(
                "Bank Account / Card (optional)",
                ["— None —"] + list(account_options.keys()) + list(card_options.keys()),
            )

        remarks = st.text_area("Remarks", placeholder="Optional note about this transaction")
        attachment = st.file_uploader("Attachment (optional)", type=["png", "jpg", "jpeg", "pdf"])

        submitted = st.form_submit_button("Save Transaction", use_container_width=True)

        if submitted:
            if amount <= 0:
                st.error("Amount must be greater than 0.")
            else:
                category_id = None
                if category_choice and matching_categories:
                    idx = category_names.index(category_choice)
                    category_id = matching_categories[idx].id

                bank_account_id = account_options.get(source_choice)
                credit_card_id = card_options.get(source_choice)

                attachment_path = None
                if attachment is not None:
                    ext = os.path.splitext(attachment.name)[1]
                    fname = f"{uuid.uuid4().hex}{ext}"
                    save_path = os.path.join(UPLOAD_DIR, fname)
                    with open(save_path, "wb") as f:
                        f.write(attachment.getbuffer())
                    attachment_path = os.path.join("uploads", fname)

                combined_dt = datetime.combine(txn_date, txn_time)

                with get_session() as db:
                    db.add(
                        Transaction(
                            user_id=user_id,
                            date=combined_dt,
                            category_id=category_id,
                            txn_type=txn_type,
                            amount=amount,
                            payment_method=payment_method,
                            bank_account_id=bank_account_id,
                            credit_card_id=credit_card_id,
                            remarks=remarks,
                            attachment_path=attachment_path,
                        )
                    )
                    # Keep the linked account/card in sync immediately.
                    apply_transaction_effect(
                        db, txn_type, amount,
                        bank_account_id=bank_account_id,
                        credit_card_id=credit_card_id,
                        sign=1,
                    )
                st.success("Transaction saved.")
                st.rerun()

st.write("")

# -----------------------------------------------------------------
# Filters
# -----------------------------------------------------------------
with get_session() as db:
    all_txns = (
        db.query(Transaction)
        .filter(Transaction.user_id == user_id)
        .order_by(Transaction.date.desc())
        .all()
    )
    txn_data = []
    for t in all_txns:
        cat = category_lookup.get(t.category_id)
        source = "—"
        if t.bank_account_id:
            acc = next((a for a in accounts if a.id == t.bank_account_id), None)
            source = f"🏦 {acc.bank_name}" if acc else "🏦 (deleted account)"
        elif t.credit_card_id:
            crd = next((c for c in cards if c.id == t.credit_card_id), None)
            source = f"💳 {crd.bank_name}" if crd else "💳 (deleted card)"
        txn_data.append({
            "id": t.id,
            "date": t.date,
            "category": f"{cat.icon or ''} {cat.name}".strip() if cat else "Uncategorized",
            "type": t.txn_type,
            "amount": t.amount,
            "payment_method": t.payment_method,
            "source": source,
            "bank_account_id": t.bank_account_id,
            "credit_card_id": t.credit_card_id,
            "remarks": t.remarks,
        })

filt_col1, filt_col2, filt_col3 = st.columns(3)
with filt_col1:
    filter_type = st.selectbox("Filter by Type", ["All", "debit", "credit"])
with filt_col2:
    filter_category = st.selectbox("Filter by Category", ["All"] + sorted({t["category"] for t in txn_data}))
with filt_col3:
    filter_source = st.selectbox("Filter by Source", ["All"] + sorted({t["source"] for t in txn_data}))

filtered = txn_data
if filter_type != "All":
    filtered = [t for t in filtered if t["type"] == filter_type]
if filter_category != "All":
    filtered = [t for t in filtered if t["category"] == filter_category]
if filter_source != "All":
    filtered = [t for t in filtered if t["source"] == filter_source]

st.write("")

# -----------------------------------------------------------------
# Transaction table
# -----------------------------------------------------------------
if not filtered:
    st.info("No transactions match your filters yet. Add one above, or adjust the filters.")
else:
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    header_cols = st.columns([1.3, 1.6, 1, 1.2, 1.3, 1.6, 0.6, 0.6])
    for col, label in zip(header_cols, ["Date", "Category", "Type", "Amount", "Method", "Source", "", ""]):
        col.markdown(f"**{label}**")

    for t in filtered:
        row_cols = st.columns([1.3, 1.6, 1, 1.2, 1.3, 1.6, 0.6, 0.6])
        row_cols[0].write(t["date"].strftime("%Y-%m-%d %H:%M"))
        row_cols[1].write(t["category"])
        pill_kind = "green" if t["type"] == "credit" else "red"
        row_cols[2].markdown(f'<span class="pill pill-{pill_kind}">{t["type"]}</span>', unsafe_allow_html=True)
        row_cols[3].write(format_money(t["amount"]))
        row_cols[4].write(t["payment_method"] or "—")
        row_cols[5].write(t["source"])
        if row_cols[6].button("✏️", key=f"edit_txn_{t['id']}"):
            st.session_state["editing_txn_id"] = t["id"]
            st.rerun()
        if row_cols[7].button("🗑️", key=f"delete_txn_{t['id']}"):
            st.session_state["deleting_txn_id"] = t["id"]
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

# -----------------------------------------------------------------
# Edit transaction
# -----------------------------------------------------------------
editing_id = st.session_state.get("editing_txn_id")
if editing_id:
    editing_txn = next((t for t in txn_data if t["id"] == editing_id), None)
    if editing_txn:
        st.markdown("---")
        st.markdown("#### ✏️ Edit Transaction")
        with st.form("edit_transaction_form"):
            c1, c2, c3 = st.columns(3)
            with c1:
                e_date = st.date_input("Date *", value=editing_txn["date"].date())
                e_time = st.time_input("Time *", value=editing_txn["date"].time())
            with c2:
                e_amount = st.number_input("Amount *", min_value=0.01, step=10.0, value=float(editing_txn["amount"]))
                e_type = st.radio("Type", ["debit", "credit"], horizontal=True,
                                   index=0 if editing_txn["type"] == "debit" else 1)
            with c3:
                e_payment_method = st.selectbox(
                    "Payment Method",
                    ["Cash", "Bank Transfer", "Credit Card", "Debit Card", "Mobile Wallet", "Other"],
                )
            e_remarks = st.text_area("Remarks", value=editing_txn["remarks"] or "")

            save_col, cancel_col = st.columns(2)
            with save_col:
                save_clicked = st.form_submit_button("💾 Save Changes", use_container_width=True)
            with cancel_col:
                cancel_clicked = st.form_submit_button("Cancel", use_container_width=True)

            if save_clicked:
                combined_dt = datetime.combine(e_date, e_time)
                with get_session() as db:
                    txn_obj = db.get(Transaction, editing_id)
                    # 1) Reverse the OLD effect before changing anything.
                    apply_transaction_effect(
                        db, txn_obj.txn_type, txn_obj.amount,
                        bank_account_id=txn_obj.bank_account_id,
                        credit_card_id=txn_obj.credit_card_id,
                        sign=-1,
                    )
                    # 2) Update the transaction's own fields.
                    txn_obj.date = combined_dt
                    txn_obj.amount = e_amount
                    txn_obj.txn_type = e_type
                    txn_obj.payment_method = e_payment_method
                    txn_obj.remarks = e_remarks
                    # 3) Apply the NEW effect (source/account unchanged in this edit form).
                    apply_transaction_effect(
                        db, txn_obj.txn_type, txn_obj.amount,
                        bank_account_id=txn_obj.bank_account_id,
                        credit_card_id=txn_obj.credit_card_id,
                        sign=1,
                    )
                st.session_state["editing_txn_id"] = None
                st.success("Transaction updated.")
                st.rerun()

            if cancel_clicked:
                st.session_state["editing_txn_id"] = None
                st.rerun()

# -----------------------------------------------------------------
# Delete confirmation
# -----------------------------------------------------------------
deleting_id = st.session_state.get("deleting_txn_id")
if deleting_id:
    deleting_txn = next((t for t in txn_data if t["id"] == deleting_id), None)
    if deleting_txn:
        st.markdown("---")
        st.warning(
            f"⚠️ Delete this {deleting_txn['type']} of {format_money(deleting_txn['amount'])} "
            f"on {deleting_txn['date']:%Y-%m-%d}? Its effect on the linked account/card balance "
            "will be reversed. This cannot be undone."
        )
        confirm_col, cancel_col = st.columns(2)
        with confirm_col:
            if st.button("🗑️ Yes, delete permanently", use_container_width=True, key="confirm_delete_txn"):
                with get_session() as db:
                    txn_obj = db.get(Transaction, deleting_id)
                    if txn_obj:
                        apply_transaction_effect(
                            db, txn_obj.txn_type, txn_obj.amount,
                            bank_account_id=txn_obj.bank_account_id,
                            credit_card_id=txn_obj.credit_card_id,
                            sign=-1,
                        )
                        db.delete(txn_obj)
                st.session_state["deleting_txn_id"] = None
                st.success("Transaction deleted and balance reversed.")
                st.rerun()
        with cancel_col:
            if st.button("Cancel", use_container_width=True, key="cancel_delete_txn"):
                st.session_state["deleting_txn_id"] = None
                st.rerun()
