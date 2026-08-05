"""
models/user.py
---------------
User account model. Password hashing lands in Sprint 6 (Authentication)
— for Sprint 1 we just define the schema so the table exists and other
modules can reference user_id as a foreign key.
"""

from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.orm import relationship

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(120), nullable=True)
    role = Column(String(20), default="user", nullable=False)  # 'user' | 'admin'
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # One user can have many bank accounts, cards, transactions.
    bank_accounts = relationship("BankAccount", back_populates="owner", cascade="all, delete-orphan")
    credit_cards = relationship("CreditCard", back_populates="owner", cascade="all, delete-orphan")
    transactions = relationship("Transaction", back_populates="owner", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User {self.username}>"
