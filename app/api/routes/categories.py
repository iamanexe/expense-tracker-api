from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.auth import get_current_user
from app.models.entities import Category, User
from app.schemas.common import CategoryCreate, CategoryOut
from app.services.resource_service import create_category, delete_owned, update_category

router = APIRouter(prefix="/categories", tags=["categories"])


@router.post("", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def create(data: CategoryCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    try:
        return create_category(db, user.id, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Category name already exists") from None


@router.get("", response_model=list[CategoryOut])
def list_all(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.scalars(select(Category).where(Category.user_id == user.id).order_by(Category.name)).all()


@router.put("/{item_id}", response_model=CategoryOut)
def update(item_id: UUID, data: CategoryCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    try:
        return update_category(db, user.id, item_id, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Category name already exists") from None


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(item_id: UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    try:
        delete_owned(db, Category, user.id, item_id, "Category")
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Category is referenced by transactions or budgets") from None

