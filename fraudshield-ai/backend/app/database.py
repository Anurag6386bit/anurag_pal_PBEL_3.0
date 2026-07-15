"""
database.py
------------
SQLite database setup (PRD ka "Database Design" section — Transactions,
FraudAlerts, Investigations tables). SQLite isliye chuna kyunki ye project
demo/portfolio ke liye hai — lightweight, zero-setup, easily PostgreSQL mein
swap ho sakta hai production ke liye.
"""

from sqlalchemy import (
    create_engine, Column, String, Float, Integer, DateTime, Text
)
from sqlalchemy.orm import sessionmaker, declarative_base
import datetime
import os

BASE_DIR = os.path.dirname(__file__)
DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'fraudshield.db')}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Transaction(Base):
    __tablename__ = "transactions"

    transaction_id = Column(String, primary_key=True)
    customer_id = Column(String, index=True)
    amount = Column(Float)
    currency = Column(String, default="INR")
    merchant_category = Column(String)
    country = Column(String)
    payment_type = Column(String)
    txn_hour = Column(Integer)
    is_new_device = Column(Integer)
    distance_from_home_km = Column(Float)
    risk_score = Column(Float)
    prediction = Column(String)       # "Fraud" / "Genuine"
    risk_level = Column(String)       # Low / Medium / High / Critical
    status = Column(String, default="Pending")  # Approved / Review / Blocked
    explanation = Column(Text)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class Investigation(Base):
    __tablename__ = "investigations"

    case_id = Column(String, primary_key=True)
    transaction_id = Column(String, index=True)
    analyst = Column(String, default="Unassigned")
    notes = Column(Text, default="")
    resolution = Column(String, default="Open")  # Open / Closed - Confirmed Fraud / Closed - False Positive
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()