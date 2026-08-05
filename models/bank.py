"""
models/bank.py
--------------
Bank account model — Phase 3 of the roadmap, defined now so the
Dashboard (Phase 5) has real tables to query against from day one
instead of being built against mock data and reworked later.
"""

from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from database import Base


class BankAccount(Base):
    __tablename__ = "bank_accounts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    bank_name = Column(String(100), nullable=False)
    account_type = Column(String(50), nullable=False)   # Savings, Checking, etc.
    account_number = Column(String(50), nullable=False)  # store masked/last-4 in UI layer
    branch = Column(String(100), nullable=True)
    current_balance = Column(Float, default=0.0, nullable=False)
    currency = Column(String(10), default="USD", nullable=False)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner = relationship("User", back_populates="bank_accounts")
    transactions = relationship("Transaction", back_populates="bank_account")

    def masked_account_number(self) -> str:
        """Show only the last 4 digits, e.g. '**** **** **** 4321'."""
        digits = "".join(ch for ch in self.account_number if ch.isdigit())
        if len(digits) <= 4:
            return self.account_number
        return f"**** {digits[-4:]}"

    def __repr__(self):
        return f"<BankAccount {self.bank_name} - {self.account_type}>"
