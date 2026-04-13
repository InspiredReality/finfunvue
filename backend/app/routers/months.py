from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Month, Transaction
from ..schemas import MonthCreate, MonthRead, TransactionRead

router = APIRouter(prefix="/months", tags=["months"])


@router.get("/", response_model=list[MonthRead])
def list_months(year: int = 2026, db: Session = Depends(get_db)):
    return db.query(Month).filter(Month.year == year).order_by(Month.id).all()


@router.get("/{month_id}", response_model=MonthRead)
def get_month(month_id: int, db: Session = Depends(get_db)):
    month = db.get(Month, month_id)
    if not month:
        raise HTTPException(status_code=404, detail="Month not found")
    return month


@router.get("/{month_id}/transactions", response_model=list[TransactionRead])
def get_month_transactions(month_id: int, db: Session = Depends(get_db)):
    month = db.get(Month, month_id)
    if not month:
        raise HTTPException(status_code=404, detail="Month not found")
    return (
        db.query(Transaction)
        .filter(Transaction.month_id == month_id)
        .order_by(Transaction.day, Transaction.id)
        .all()
    )


@router.post("/", response_model=MonthRead, status_code=status.HTTP_201_CREATED)
def create_month(payload: MonthCreate, db: Session = Depends(get_db)):
    existing = db.query(Month).filter(
        Month.name == payload.name, Month.year == payload.year
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="Month already exists")
    month = Month(**payload.model_dump())
    db.add(month)
    db.commit()
    db.refresh(month)
    return month
