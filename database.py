"""
database.py
------------
Single source of truth for the SQLAlchemy engine, session, and Base.

Why this pattern?
Every model file imports `Base` from here so they all register on the
same metadata object. Every page/util imports `get_session()` so we
never juggle multiple engines or leak connections. This is the
standard "Base + sessionmaker" pattern used in production SQLAlchemy
apps, and it's what makes swapping SQLite -> Postgres later a
one-line change (just DATABASE_URL in config.py).
"""

import os
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from config import DATABASE_URL, DATABASE_DIR

# Make sure the database/ folder exists before SQLite tries to create
# the .db file inside it.
os.makedirs(DATABASE_DIR, exist_ok=True)

# `check_same_thread=False` is required for SQLite when it's accessed
# from Streamlit's multi-threaded execution model. This flag is a
# no-op for Postgres, so it's safe to leave in for production too.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args, echo=False)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)

Base = declarative_base()


@contextmanager
def get_session():
    """
    Context-managed session so every caller is guaranteed a commit on
    success, a rollback on error, and that the connection is always
    closed. Usage:

        with get_session() as db:
            db.add(some_object)
    """
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def init_db():
    """
    Creates all tables that have been registered on Base.metadata.
    Import all model modules before calling this so their tables are
    registered — see app.py for where this is called.
    """
    Base.metadata.create_all(bind=engine)
