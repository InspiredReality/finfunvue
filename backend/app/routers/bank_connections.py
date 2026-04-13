"""
Bank API integration router — boilerplate for future Plaid / Open Banking wiring.

Endpoints:
  POST /bank-connections/         — register a new bank connection
  GET  /bank-connections/         — list all connections
  GET  /bank-connections/{id}     — get one connection
  POST /bank-connections/{id}/sync — trigger a manual sync (stub)
  DELETE /bank-connections/{id}   — revoke & delete a connection

When you're ready to add Plaid:
  1. pip install plaid-python
  2. Fill PLAID_CLIENT_ID / PLAID_SECRET in .env
  3. Implement the create_link_token + exchange_public_token flow below.
"""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import BankConnection
from ..schemas import BankConnectionCreate, BankConnectionRead
from ..config import settings

router = APIRouter(prefix="/bank-connections", tags=["bank-connections"])


# ---------------------------------------------------------------------------
# CRUD
# ---------------------------------------------------------------------------

@router.get("/", response_model=list[BankConnectionRead])
def list_connections(db: Session = Depends(get_db)):
    return db.query(BankConnection).all()


@router.get("/{connection_id}", response_model=BankConnectionRead)
def get_connection(connection_id: int, db: Session = Depends(get_db)):
    conn = db.get(BankConnection, connection_id)
    if not conn:
        raise HTTPException(status_code=404, detail="Bank connection not found")
    return conn


@router.post("/", response_model=BankConnectionRead, status_code=status.HTTP_201_CREATED)
def create_connection(payload: BankConnectionCreate, db: Session = Depends(get_db)):
    conn = BankConnection(**payload.model_dump())
    db.add(conn)
    db.commit()
    db.refresh(conn)
    return conn


@router.delete("/{connection_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_connection(connection_id: int, db: Session = Depends(get_db)):
    conn = db.get(BankConnection, connection_id)
    if not conn:
        raise HTTPException(status_code=404, detail="Bank connection not found")
    # TODO: call provider revoke endpoint before deleting
    db.delete(conn)
    db.commit()


# ---------------------------------------------------------------------------
# Plaid-style link flow (stubs — implement when adding real bank API)
# ---------------------------------------------------------------------------

@router.post("/plaid/create-link-token")
def create_link_token():
    """
    Step 1 of Plaid Link: returns a link_token the frontend opens in Plaid Link.

    Stub — implement with:
        from plaid.api import plaid_api
        from plaid.model.link_token_create_request import LinkTokenCreateRequest
        …
    """
    # TODO: call plaid.link_token_create(...)
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Plaid integration not yet configured. Set PLAID_CLIENT_ID and PLAID_SECRET in .env",
    )


@router.post("/plaid/exchange-public-token")
def exchange_public_token(public_token: str, db: Session = Depends(get_db)):
    """
    Step 2 of Plaid Link: exchange the one-time public_token for a persistent access_token.

    Stub — implement with:
        response = plaid_client.item_public_token_exchange(...)
        access_token = response["access_token"]
        item_id = response["item_id"]
        …save to BankConnection…
    """
    # TODO: implement token exchange
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Plaid token exchange not yet implemented",
    )


# ---------------------------------------------------------------------------
# Sync stub
# ---------------------------------------------------------------------------

@router.post("/{connection_id}/sync", response_model=BankConnectionRead)
def sync_transactions(connection_id: int, db: Session = Depends(get_db)):
    """
    Trigger a manual pull of new transactions from the bank API.

    Stub — implement with:
        transactions = plaid_client.transactions_get(access_token, start_date, end_date)
        … upsert into Transaction table …
    """
    conn = db.get(BankConnection, connection_id)
    if not conn:
        raise HTTPException(status_code=404, detail="Bank connection not found")
    if not conn.is_active or not conn.access_token:
        raise HTTPException(status_code=400, detail="Connection is not active")

    # TODO: call bank API and upsert transactions
    conn.last_synced = datetime.now(timezone.utc)
    db.commit()
    db.refresh(conn)
    return conn
