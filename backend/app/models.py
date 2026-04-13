"""
SQLAlchemy ORM models.

Schema mirrors the FinFun cashflow spreadsheet:
  - Month      : calendar month section (Jan–Dec)
  - Account    : BMO / Chase / Discover (+ future bank API connections)
  - Transaction: individual ledger row (one per CSV row with a description)
  - BankConnection: OAuth token store for future Plaid / bank API integration
"""

from datetime import datetime
from sqlalchemy import (
    Boolean, Column, DateTime, Float,
    ForeignKey, Integer, String, UniqueConstraint,
)
from sqlalchemy.orm import relationship
from .database import Base


class Month(Base):
    __tablename__ = "months"

    id         = Column(Integer, primary_key=True, index=True)
    name       = Column(String(3), nullable=False)   # "Jan", "Feb", …
    year       = Column(Integer,   nullable=False)   # 2026
    created_at = Column(DateTime, default=datetime.utcnow)

    transactions = relationship("Transaction", back_populates="month",
                                cascade="all, delete-orphan",
                                order_by="Transaction.day")

    __table_args__ = (
        UniqueConstraint("name", "year", name="uq_month_year"),
    )

    def __repr__(self):
        return f"<Month {self.name} {self.year}>"


class Account(Base):
    """
    Represents a bank account.
    External account IDs will be populated once bank APIs are connected.
    """
    __tablename__ = "accounts"

    id                 = Column(Integer, primary_key=True, index=True)
    name               = Column(String,  nullable=False, unique=True)  # "BMO", "Chase", "Discover"
    institution        = Column(String,  nullable=True)
    account_type       = Column(String,  nullable=True)  # "checking" | "savings" | "credit"
    # Populated by bank API integration
    external_account_id = Column(String, nullable=True)
    bank_connection_id  = Column(Integer, ForeignKey("bank_connections.id"), nullable=True)

    bank_connection = relationship("BankConnection", back_populates="accounts")

    def __repr__(self):
        return f"<Account {self.name}>"


class Transaction(Base):
    """
    One ledger row from the cashflow spreadsheet.
    Amounts are the delta applied to each account on that day;
    balances are the running totals after the transaction.
    """
    __tablename__ = "transactions"

    id          = Column(Integer, primary_key=True, index=True)
    month_id    = Column(Integer, ForeignKey("months.id"), nullable=False, index=True)

    day         = Column(Integer,  nullable=True)   # day of month (1–31)
    description = Column(String,   nullable=False, default="")

    # Transaction amounts (signed: negative = money out)
    bmo_amount      = Column(Float, nullable=True)
    chase_amount    = Column(Float, nullable=True)
    discover_amount = Column(Float, nullable=True)

    # Running totals at the time of this row
    running_total    = Column(Float, nullable=True)
    bmo_balance      = Column(Float, nullable=True)
    chase_balance    = Column(Float, nullable=True)
    discover_balance = Column(Float, nullable=True)

    is_actual    = Column(Boolean, default=False)  # marks an ACTUAL snapshot row
    notes        = Column(String,  nullable=True)
    created_at   = Column(DateTime, default=datetime.utcnow)
    updated_at   = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    month = relationship("Month", back_populates="transactions")

    def __repr__(self):
        return f"<Transaction day={self.day} '{self.description}'>"


class BankConnection(Base):
    """
    Stores OAuth credentials for a linked bank (Plaid, etc.).
    Tokens should be encrypted at rest before production use.
    """
    __tablename__ = "bank_connections"

    id            = Column(Integer, primary_key=True, index=True)
    bank_name     = Column(String,  nullable=False)
    provider      = Column(String,  nullable=True, default="plaid")  # "plaid" | "mx" | "finicity"
    access_token  = Column(String,  nullable=True)   # TODO: encrypt before prod
    refresh_token = Column(String,  nullable=True)
    item_id       = Column(String,  nullable=True)   # Plaid item_id
    is_active     = Column(Boolean, default=False)
    last_synced   = Column(DateTime, nullable=True)
    created_at    = Column(DateTime, default=datetime.utcnow)

    accounts = relationship("Account", back_populates="bank_connection")

    def __repr__(self):
        return f"<BankConnection {self.bank_name} active={self.is_active}>"
