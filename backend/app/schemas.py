"""
Pydantic v2 schemas for request/response validation.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


# ---------------------------------------------------------------------------
# Month
# ---------------------------------------------------------------------------

class MonthBase(BaseModel):
    name: str
    year: int


class MonthCreate(MonthBase):
    pass


class MonthRead(MonthBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


# ---------------------------------------------------------------------------
# Transaction
# ---------------------------------------------------------------------------

class TransactionBase(BaseModel):
    day: Optional[int] = None
    description: str = ""
    bmo_amount: Optional[float] = None
    chase_amount: Optional[float] = None
    discover_amount: Optional[float] = None
    running_total: Optional[float] = None
    bmo_balance: Optional[float] = None
    chase_balance: Optional[float] = None
    discover_balance: Optional[float] = None
    is_actual: bool = False
    notes: Optional[str] = None


class TransactionCreate(TransactionBase):
    month_id: int


class TransactionUpdate(TransactionBase):
    pass


class TransactionRead(TransactionBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    month_id: int
    created_at: datetime
    updated_at: datetime


# ---------------------------------------------------------------------------
# Account
# ---------------------------------------------------------------------------

class AccountBase(BaseModel):
    name: str
    institution: Optional[str] = None
    account_type: Optional[str] = None


class AccountCreate(AccountBase):
    pass


class AccountRead(AccountBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    external_account_id: Optional[str] = None
    bank_connection_id: Optional[int] = None


# ---------------------------------------------------------------------------
# BankConnection
# ---------------------------------------------------------------------------

class BankConnectionBase(BaseModel):
    bank_name: str
    provider: str = "plaid"


class BankConnectionCreate(BankConnectionBase):
    pass


class BankConnectionRead(BankConnectionBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool
    last_synced: Optional[datetime] = None
    created_at: datetime
