"""
models/__init__.py
-------------------
Importing every model module here means a single `import models`
(as done in app.py before init_db()) registers ALL tables on
Base.metadata. Without this, SQLAlchemy would only create tables for
models that happened to be imported somewhere else first — an easy
and confusing bug to hit as the project grows.
"""

from .user import User
from .bank import BankAccount
from .credit_card import CreditCard
from .transaction import Transaction, Category
from .settings import UserSettings

__all__ = ["User", "BankAccount", "CreditCard", "Transaction", "Category", "UserSettings"]
