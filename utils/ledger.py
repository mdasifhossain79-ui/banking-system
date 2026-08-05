"""
utils/ledger.py
----------------
Every transaction has a side effect on either a bank account's
balance or a credit card's current due. Centralizing that logic here
(instead of duplicating it in add/edit/delete handlers on the
Transactions page) means there's exactly ONE place that knows the
rule "debit reduces bank balance, credit increases it" etc. — so it
can't drift out of sync between the three call sites.

Rules:
  Bank account:
    - credit (money in)  -> balance increases
    - debit  (money out) -> balance decreases
  Credit card:
    - debit  (a purchase) -> current_due increases
    - credit (a payment)  -> current_due decreases
"""

from models import BankAccount, CreditCard


def apply_transaction_effect(db, txn_type: str, amount: float,
                              bank_account_id: int = None,
                              credit_card_id: int = None,
                              sign: int = 1):
    """
    Applies (sign=1) or reverses (sign=-1) a transaction's effect on
    its linked account/card. Called with sign=-1 before an edit/delete
    to undo the old effect, then sign=1 to apply the new one.
    """
    direction = 1 if txn_type == "credit" else -1
    delta = direction * amount * sign

    if bank_account_id:
        account = db.get(BankAccount, bank_account_id)
        if account:
            account.current_balance += delta

    if credit_card_id:
        card = db.get(CreditCard, credit_card_id)
        if card:
            # Credit card semantics are inverted vs. a bank account:
            # a debit (purchase) INCREASES what's owed, a credit
            # (payment) DECREASES it — so we flip the sign here.
            card.current_due -= delta
