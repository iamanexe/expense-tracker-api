from datetime import date
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.auth import get_current_user
from app.models.entities import Transaction, TransactionType, User
from app.schemas.common import TransactionCreate, TransactionOut
from app.services.resource_service import create_transaction, delete_owned, update_transaction

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.post("", response_model=TransactionOut, status_code=status.HTTP_201_CREATED)
def create(data: TransactionCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return create_transaction(db, user.id, data)


@router.get("", response_model=list[TransactionOut])
def list_all(category_id: UUID | None = None, transaction_type: TransactionType | None = None,
             min_amount: Decimal | None = Query(default=None, ge=0), max_amount: Decimal | None = Query(default=None, ge=0),
             start_date: date | None = None, end_date: date | None = None,
             limit: int = Query(default=50, ge=1, le=100), offset: int = Query(default=0, ge=0),
             db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(422, "start_date must be on or before end_date")
    query = select(Transaction).where(Transaction.user_id == user.id)
    if category_id is not None:
        query = query.where(Transaction.category_id == category_id)
    if transaction_type is not None:
        query = query.where(Transaction.transaction_type == transaction_type)
    if min_amount is not None:
        query = query.where(Transaction.amount >= min_amount)
    if max_amount is not None:
        query = query.where(Transaction.amount <= max_amount)
    if start_date:
        query = query.where(Transaction.transaction_date >= start_date)
    if end_date:
        query = query.where(Transaction.transaction_date <= end_date)
    return db.scalars(query.order_by(Transaction.transaction_date.desc(), Transaction.id).limit(limit).offset(offset)).all()


@router.get("/{item_id}", response_model=TransactionOut)
def get_one(item_id: UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = db.scalar(select(Transaction).where(Transaction.id == item_id, Transaction.user_id == user.id))
    if item is None:
        raise HTTPException(404, "Transaction not found")
    return item


@router.put("/{item_id}", response_model=TransactionOut)
def update(item_id: UUID, data: TransactionCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return update_transaction(db, user.id, item_id, data)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(item_id: UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    delete_owned(db, Transaction, user.id, item_id, "Transaction")
    return Response(status_code=204)
