from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.entities import Budget, Category, Transaction
from app.schemas.common import BudgetCreate, CategoryCreate, TransactionCreate


def owned_category(db: Session, user_id: UUID, category_id: UUID) -> Category:
    category = db.scalar(select(Category).where(Category.id == category_id, Category.user_id == user_id))
    if category is None:
        raise HTTPException(status_code=404, detail="Category not found")
    return category


def create_category(db: Session, user_id: UUID, data: CategoryCreate) -> Category:
    category = Category(user_id=user_id, name=data.name.strip())
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


def update_category(db: Session, user_id: UUID, item_id: UUID, data: CategoryCreate) -> Category:
    item = db.scalar(select(Category).where(Category.id == item_id, Category.user_id == user_id))
    if item is None:
        raise HTTPException(status_code=404, detail="Category not found")
    item.name = data.name.strip()
    db.commit()
    db.refresh(item)
    return item


def delete_owned(db: Session, model, user_id: UUID, item_id: UUID, label: str) -> None:
    item = db.scalar(select(model).where(model.id == item_id, model.user_id == user_id))
    if item is None:
        raise HTTPException(status_code=404, detail=f"{label} not found")
    db.delete(item)
    db.commit()


def create_transaction(db: Session, user_id: UUID, data: TransactionCreate) -> Transaction:
    owned_category(db, user_id, data.category_id)
    item = Transaction(user_id=user_id, **data.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update_transaction(db: Session, user_id: UUID, item_id: UUID, data: TransactionCreate) -> Transaction:
    item = db.scalar(select(Transaction).where(Transaction.id == item_id, Transaction.user_id == user_id))
    if item is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    owned_category(db, user_id, data.category_id)
    for key, value in data.model_dump().items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item


def create_budget(db: Session, user_id: UUID, data: BudgetCreate) -> Budget:
    owned_category(db, user_id, data.category_id)
    exists = db.scalar(select(Budget.id).where(Budget.user_id == user_id, Budget.category_id == data.category_id,
                                              Budget.month == data.month, Budget.year == data.year))
    if exists:
        raise HTTPException(status_code=409, detail="Budget already exists for this category and period")
    item = Budget(user_id=user_id, **data.model_dump())
    db.add(item)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Budget already exists for this category and period") from None
    db.refresh(item)
    return item


def update_budget(db: Session, user_id: UUID, item_id: UUID, data: BudgetCreate) -> Budget:
    item = db.scalar(select(Budget).where(Budget.id == item_id, Budget.user_id == user_id))
    if item is None:
        raise HTTPException(status_code=404, detail="Budget not found")
    owned_category(db, user_id, data.category_id)
    duplicate = db.scalar(select(Budget.id).where(Budget.user_id == user_id, Budget.category_id == data.category_id,
        Budget.month == data.month, Budget.year == data.year, Budget.id != item_id))
    if duplicate:
        raise HTTPException(status_code=409, detail="Budget already exists for this category and period")
    for key, value in data.model_dump().items():
        setattr(item, key, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Budget already exists for this category and period") from None
    db.refresh(item)
    return item
