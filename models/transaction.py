"""
models/transaction.py
----------------------
Transaction model (Phase 4) plus a lightweight Category model, since
you listed "Categories" as its own table in the DB design. Keeping
categories in their own table (instead of a free-text string) means
Reports (Phase 6) can group/filter cleanly and Settings (Phase 8) can
let users manage the category list without touching code.

A transaction belongs to a user, and optionally to EITHER a bank
account OR a credit card (never both) — that's enforced at the form
level in later sprints, not in the schema, to keep SQLite simple.
"""

from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship

from database import Base


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False)
    kind = Column(String(10), nullable=False, default="expense")  # 'expense' | 'income'
    icon = Column(String(10), nullable=True)  # emoji, e.g. "🍔"

    transactions = relationship("Transaction", back_populates="category")

    def __repr__(self):
        return f"<Category {self.name}>"


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    date = Column(DateTime, default=datetime.utcnow, nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    txn_type = Column(String(10), nullable=False)  # 'credit' | 'debit'
    amount = Column(Float, nullable=False)
    payment_method = Column(String(50), nullable=True)  # Cash, Card, Bank Transfer...

    bank_account_id = Column(Integer, ForeignKey("bank_accounts.id"), nullable=True)
    credit_card_id = Column(Integer, ForeignKey("credit_cards.id"), nullable=True)

    remarks = Column(Text, nullable=True)
    attachment_path = Column(String(255), nullable=True)  # optional receipt/file path

    owner = relationship("User", back_populates="transactions")
    category = relationship("Category", back_populates="transactions")
    bank_account = relationship("BankAccount", back_populates="transactions")
    credit_card = relationship("CreditCard", back_populates="transactions")

    def __repr__(self):
        return f"<Transaction {self.txn_type} {self.amount} on {self.date:%Y-%m-%d}>"
