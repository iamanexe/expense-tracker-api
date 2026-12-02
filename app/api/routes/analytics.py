from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.auth import get_current_user
from app.models.entities import User
from app.schemas.analytics import BudgetStatus, CategoryBreakdown, MonthlyTotal, Summary
from app.services import analytics_service

router = APIRouter(prefix="/analytics", tags=["analytics"])


def validate_range(start_date: date | None, end_date: date | None):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(422, "start_date must be on or before end_date")


@router.get("/summary", response_model=Summary)
def summary(start_date: date | None = None, end_date: date | None = None, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    validate_range(start_date, end_date)
    return analytics_service.summary(db, user.id, start_date, end_date)


@router.get("/category-breakdown", response_model=list[CategoryBreakdown])
def breakdown(start_date: date | None = None, end_date: date | None = None, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    validate_range(start_date, end_date)
    return analytics_service.category_breakdown(db, user.id, start_date, end_date)


@router.get("/monthly", response_model=list[MonthlyTotal])
def monthly(start_date: date | None = None, end_date: date | None = None, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    validate_range(start_date, end_date)
    return analytics_service.monthly(db, user.id, start_date, end_date)


@router.get("/budget-status", response_model=list[BudgetStatus])
def budget_status(start_date: date | None = None, end_date: date | None = None,
                  db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    validate_range(start_date, end_date)
    return analytics_service.budget_status(db, user.id, start_date, end_date)
