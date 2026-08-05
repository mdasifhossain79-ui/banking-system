"""
pages/2_💳_Credit_Cards.py
---------------------------
Sprint 2: full Credit Card CRUD.

Layout:
  1. "+ Add New Card" form (collapsed by default so the page opens on
     the card list, not an empty form)
  2. Grid of existing cards, each showing masked number, status pill,
     limit/due/available, a utilization bar, and Edit/Delete actions

Edit state is tracked in st.session_state so clicking "Edit" on one
card re-renders that card's form in place without losing your spot
on the page (Streamlit reruns the whole script on every interaction,
so session_state is how we remember "which card is being edited").
"""

import streamlit as st

from database import get_session
from models import CreditCard
from utils.helper import (
    load_css,
    format_money,
    status_pill,
    status_kind,
    utilization_bar,
    get_current_user_id,
)
from utils.auth import render_user_badge

load_css()
render_user_badge()

CARD_TYPES = ["Visa", "Mastercard", "American Express", "Discover", "Other"]
STATUSES = ["Active", "Blocked", "Closed"]

user_id = get_current_user_id()

st.markdown("### 💳 Credit Cards")
st.caption("Add, edit, and track all your credit cards in one place.")

# -----------------------------------------------------------------
# Add New Card
# -----------------------------------------------------------------
with st.expander("➕ Add New Card", expanded=False):
    with st.form("add_card_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            bank_name = st.text_input("Bank Name *")
            card_type = st.selectbox("Card Type *", CARD_TYPES)
            card_number = st.text_input("Card Number *", placeholder="e.g. 4111 1111 1111 1234")
        with c2:
            credit_limit = st.number_input("Credit Limit *", min_value=0.0, step=100.0)
            current_due = st.number_input("Current Due", min_value=0.0, step=10.0)
            interest_rate = st.number_input("Interest Rate (% APR)", min_value=0.0, step=0.1)
        with c3:
            billing_date = st.number_input("Billing Date (day of month)", min_value=1, max_value=31, value=1)
            due_date = st.number_input("Due Date (day of month)", min_value=1, max_value=31, value=15)
            annual_fee = st.number_input("Annual Fee", min_value=0.0, step=5.0)

        status = st.selectbox("Status", STATUSES)
        submitted = st.form_submit_button("Save Card", use_container_width=True)

        if submitted:
            if not bank_name or not card_number:
                st.error("Bank Name and Card Number are required.")
            else:
                with get_session() as db:
                    db.add(
                        CreditCard(
                            user_id=user_id,
                            bank_name=bank_name,
                            card_type=card_type,
                            card_number=card_number,
                            credit_limit=credit_limit,
                            current_due=current_due,
                            billing_date=int(billing_date),
                            due_date=int(due_date),
                            interest_rate=interest_rate,
                            annual_fee=annual_fee,
                            status=status,
                        )
                    )
                st.success(f"{bank_name} card added.")
                st.rerun()

st.write("")

# -----------------------------------------------------------------
# Card list
# -----------------------------------------------------------------
with get_session() as db:
    cards = (
        db.query(CreditCard)
        .filter(CreditCard.user_id == user_id)
        .order_by(CreditCard.bank_name)
        .all()
    )
    # Pull out plain values while the session is open, since the
    # objects become detached once the `with` block exits.
    card_data = [
        {
            "id": c.id,
            "bank_name": c.bank_name,
            "card_type": c.card_type,
            "card_number": c.card_number,
            "masked": c.masked_card_number(),
            "credit_limit": c.credit_limit,
            "current_due": c.current_due,
            "available_limit": c.available_limit,
            "utilization_pct": c.utilization_pct,
            "billing_date": c.billing_date,
            "due_date": c.due_date,
            "interest_rate": c.interest_rate,
            "annual_fee": c.annual_fee,
            "status": c.status,
            "transaction_count": c.transaction_count,
        }
        for c in cards
    ]

if not card_data:
    st.info("No credit cards added yet. Use **+ Add New Card** above to add your first one.")
else:
    cols_per_row = 2
    for i in range(0, len(card_data), cols_per_row):
        row_cards = card_data[i:i + cols_per_row]
        row_cols = st.columns(cols_per_row)
        for col, card in zip(row_cols, row_cards):
            with col:
                st.markdown(
                    f"""
                    <div class="content-card">
                        <div style="display:flex; justify-content:space-between; align-items:start;">
                            <div>
                                <h4 style="margin-bottom:2px;">{card['bank_name']} — {card['card_type']}</h4>
                                <div style="color:var(--text-secondary); font-size:13px;">{card['masked']}</div>
                            </div>
                            {status_pill(card['status'], status_kind(card['status']))}
                        </div>
                        <div style="display:flex; justify-content:space-between; margin-top:14px; font-size:13px; color:var(--text-secondary);">
                            <span>Credit Limit</span><span>{format_money(card['credit_limit'])}</span>
                        </div>
                        <div style="display:flex; justify-content:space-between; font-size:13px; color:var(--text-secondary);">
                            <span>Current Due</span><span style="color:var(--accent-red); font-weight:600;">{format_money(card['current_due'])}</span>
                        </div>
                        <div style="display:flex; justify-content:space-between; font-size:13px; color:var(--text-secondary); margin-bottom:8px;">
                            <span>Available</span><span style="color:var(--accent-green); font-weight:600;">{format_money(card['available_limit'])}</span>
                        </div>
                        {utilization_bar(card['utilization_pct'])}
                        <div style="font-size:11px; color:var(--text-secondary); margin-top:4px;">
                            {card['utilization_pct']}% utilized
                        </div>
                        <div style="display:flex; justify-content:space-between; margin-top:14px; font-size:12px; color:var(--text-secondary);">
                            <span>📅 Billing: day {card['billing_date']}</span>
                            <span>⏰ Due: day {card['due_date']}</span>
                        </div>
                        <div style="display:flex; justify-content:space-between; font-size:12px; color:var(--text-secondary);">
                            <span>📈 APR: {card['interest_rate']}%</span>
                            <span>💰 Annual Fee: {format_money(card['annual_fee'])}</span>
                        </div>
                        <div style="font-size:12px; color:var(--text-secondary); margin-top:4px;">
                            🧾 {card['transaction_count']} transactions
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                btn_col1, btn_col2 = st.columns(2)
                with btn_col1:
                    if st.button("✏️ Edit", key=f"edit_{card['id']}", use_container_width=True):
                        st.session_state["editing_card_id"] = card["id"]
                        st.rerun()
                with btn_col2:
                    if st.button("🗑️ Delete", key=f"delete_{card['id']}", use_container_width=True):
                        st.session_state["deleting_card_id"] = card["id"]
                        st.rerun()

# -----------------------------------------------------------------
# Edit form (shown when a card's Edit button was clicked)
# -----------------------------------------------------------------
editing_id = st.session_state.get("editing_card_id")
if editing_id:
    editing_card = next((c for c in card_data if c["id"] == editing_id), None)
    if editing_card:
        st.markdown("---")
        st.markdown(f"#### ✏️ Edit: {editing_card['bank_name']} — {editing_card['card_type']}")
        with st.form("edit_card_form"):
            c1, c2, c3 = st.columns(3)
            with c1:
                e_bank_name = st.text_input("Bank Name *", value=editing_card["bank_name"])
                e_card_type = st.selectbox(
                    "Card Type *", CARD_TYPES,
                    index=CARD_TYPES.index(editing_card["card_type"]) if editing_card["card_type"] in CARD_TYPES else 0,
                )
                e_card_number = st.text_input("Card Number *", value=editing_card["card_number"])
            with c2:
                e_credit_limit = st.number_input("Credit Limit *", min_value=0.0, step=100.0, value=float(editing_card["credit_limit"]))
                e_current_due = st.number_input("Current Due", min_value=0.0, step=10.0, value=float(editing_card["current_due"]))
                e_interest_rate = st.number_input("Interest Rate (% APR)", min_value=0.0, step=0.1, value=float(editing_card["interest_rate"] or 0))
            with c3:
                e_billing_date = st.number_input("Billing Date", min_value=1, max_value=31, value=int(editing_card["billing_date"] or 1))
                e_due_date = st.number_input("Due Date", min_value=1, max_value=31, value=int(editing_card["due_date"] or 15))
                e_annual_fee = st.number_input("Annual Fee", min_value=0.0, step=5.0, value=float(editing_card["annual_fee"] or 0))

            e_status = st.selectbox("Status", STATUSES, index=STATUSES.index(editing_card["status"]))

            save_col, cancel_col = st.columns(2)
            with save_col:
                save_clicked = st.form_submit_button("💾 Save Changes", use_container_width=True)
            with cancel_col:
                cancel_clicked = st.form_submit_button("Cancel", use_container_width=True)

            if save_clicked:
                with get_session() as db:
                    card_obj = db.get(CreditCard, editing_id)
                    card_obj.bank_name = e_bank_name
                    card_obj.card_type = e_card_type
                    card_obj.card_number = e_card_number
                    card_obj.credit_limit = e_credit_limit
                    card_obj.current_due = e_current_due
                    card_obj.interest_rate = e_interest_rate
                    card_obj.billing_date = int(e_billing_date)
                    card_obj.due_date = int(e_due_date)
                    card_obj.annual_fee = e_annual_fee
                    card_obj.status = e_status
                st.session_state["editing_card_id"] = None
                st.success("Card updated.")
                st.rerun()

            if cancel_clicked:
                st.session_state["editing_card_id"] = None
                st.rerun()

# -----------------------------------------------------------------
# Delete confirmation (shown when a card's Delete button was clicked)
# -----------------------------------------------------------------
deleting_id = st.session_state.get("deleting_card_id")
if deleting_id:
    deleting_card = next((c for c in card_data if c["id"] == deleting_id), None)
    if deleting_card:
        st.markdown("---")
        st.warning(
            f"⚠️ Delete **{deleting_card['bank_name']} — {deleting_card['card_type']}** "
            f"({deleting_card['masked']})? This also deletes its transaction history. "
            "This cannot be undone."
        )
        confirm_col, cancel_col = st.columns(2)
        with confirm_col:
            if st.button("🗑️ Yes, delete permanently", use_container_width=True):
                with get_session() as db:
                    card_obj = db.get(CreditCard, deleting_id)
                    if card_obj:
                        db.delete(card_obj)
                st.session_state["deleting_card_id"] = None
                st.success("Card deleted.")
                st.rerun()
        with cancel_col:
            if st.button("Cancel", use_container_width=True, key="cancel_delete"):
                st.session_state["deleting_card_id"] = None
                st.rerun()
