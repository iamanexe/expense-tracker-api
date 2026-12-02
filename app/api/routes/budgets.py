from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.auth import get_current_user
from app.models.entities import Budget, User
from app.schemas.common import BudgetCreate, BudgetOut
from app.services.resource_service import create_budget, delete_owned, update_budget

router = APIRouter(prefix="/budgets", tags=["budgets"])


@router.post("", response_model=BudgetOut, status_code=status.HTTP_201_CREATED)
def create(data: BudgetCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return create_budget(db, user.id, data)


@router.get("", response_model=list[BudgetOut])
def list_all(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.scalars(select(Budget).where(Budget.user_id == user.id).order_by(Budget.year.desc(), Budget.month.desc())).all()


@router.get("/{item_id}", response_model=BudgetOut)
def get_one(item_id: UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = db.scalar(select(Budget).where(Budget.id == item_id, Budget.user_id == user.id))
    if item is None:
        raise HTTPException(404, "Budget not found")
    return item


@router.put("/{item_id}", response_model=BudgetOut)
def update(item_id: UUID, data: BudgetCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return update_budget(db, user.id, item_id, data)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(item_id: UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    delete_owned(db, Budget, user.id, item_id, "Budget")
    return Response(status_code=204)

