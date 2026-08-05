"""
models/credit_card.py
---------------------
Credit card model — Phase 2 of the roadmap. Fields map directly to
what you listed: limit, due, billing/due dates, interest, annual fee,
status, etc. `available_limit` and `credit_utilization` are computed
properties rather than stored columns, so they're always derived from
current_due/credit_limit and can never drift out of sync.
"""

from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from database import Base


class CreditCard(Base):
    __tablename__ = "credit_cards"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    bank_name = Column(String(100), nullable=False)
    card_type = Column(String(50), nullable=False)        # Visa, Mastercard, Amex...
    card_number = Column(String(30), nullable=False)       # store full/enc, mask in UI
    credit_limit = Column(Float, nullable=False, default=0.0)
    current_due = Column(Float, nullable=False, default=0.0)
    billing_date = Column(Integer, nullable=True)           # day-of-month, 1-31
    due_date = Column(Integer, nullable=True)                # day-of-month, 1-31
    interest_rate = Column(Float, nullable=True)             # annual %, e.g. 24.99
    annual_fee = Column(Float, nullable=True, default=0.0)
    status = Column(String(20), default="Active", nullable=False)  # Active/Blocked/Closed
    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="credit_cards")
    transactions = relationship("Transaction", back_populates="credit_card")

    @property
    def available_limit(self) -> float:
        return max(self.credit_limit - self.current_due, 0.0)

    @property
    def utilization_pct(self) -> float:
        if not self.credit_limit:
            return 0.0
        return round((self.current_due / self.credit_limit) * 100, 1)

    @property
    def transaction_count(self) -> int:
        return len(self.transactions) if self.transactions else 0

    def masked_card_number(self) -> str:
        digits = "".join(ch for ch in self.card_number if ch.isdigit())
        if len(digits) <= 4:
            return self.card_number
        return f"**** **** **** {digits[-4:]}"

    def __repr__(self):
        return f"<CreditCard {self.bank_name} {self.card_type}>"
