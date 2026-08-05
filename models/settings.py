"""
models/settings.py
-------------------
Per-user settings, kept as its own table (rather than extra columns
on User) to match the normalized DB design in the roadmap, and so
Settings can grow (more preferences later) without touching the User
table at all.
"""

from datetime import datetime

from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey

from database import Base


class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)

    currency = Column(String(10), default="USD", nullable=False)
    theme = Column(String(10), default="dark", nullable=False)  # 'dark' | 'light'
    notify_due_dates = Column(Boolean, default=True, nullable=False)
    notify_low_balance = Column(Boolean, default=False, nullable=False)
    low_balance_threshold = Column(Integer, default=100, nullable=False)

    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<UserSettings user_id={self.user_id} currency={self.currency} theme={self.theme}>"
