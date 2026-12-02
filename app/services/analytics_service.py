from datetime import date
from decimal import Decimal
from uuid import UUID

from sqlalchemy import and_, case, extract, func, select
from sqlalchemy.orm import Session

from app.models.entities import Budget, Category, Transaction, TransactionType


def conditions(user_id: UUID, start_date: date | None, end_date: date | None):
    filters = [Transaction.user_id == user_id]
    if start_date:
        filters.append(Transaction.transaction_date >= start_date)
    if end_date:
        filters.append(Transaction.transaction_date <= end_date)
    return filters


def summary(db: Session, user_id: UUID, start_date: date | None, end_date: date | None) -> dict:
    income = case((Transaction.transaction_type == TransactionType.income, Transaction.amount), else_=0)
    expense = case((Transaction.transaction_type == TransactionType.expense, Transaction.amount), else_=0)
    row = db.execute(select(func.coalesce(func.sum(income), 0), func.coalesce(func.sum(expense), 0),
                           func.count(Transaction.id)).where(*conditions(user_id, start_date, end_date))).one()
    return {"total_income": row[0], "total_expenses": row[1], "balance": row[0] - row[1], "transaction_count": row[2]}


def category_breakdown(db: Session, user_id: UUID, start_date: date | None, end_date: date | None):
    return db.execute(select(Category.id.label("category_id"), Category.name.label("category_name"),
        func.sum(Transaction.amount).label("total")).join(Transaction, Transaction.category_id == Category.id)
        .where(*conditions(user_id, start_date, end_date), Transaction.transaction_type == TransactionType.expense)
        .group_by(Category.id, Category.name).order_by(func.sum(Transaction.amount).desc())).mappings().all()


def monthly(db: Session, user_id: UUID, start_date: date | None, end_date: date | None):
    inc = func.sum(case((Transaction.transaction_type == TransactionType.income, Transaction.amount), else_=0))
    exp = func.sum(case((Transaction.transaction_type == TransactionType.expense, Transaction.amount), else_=0))
    return db.execute(select(extract("year", Transaction.transaction_date).label("year"),
        extract("month", Transaction.transaction_date).label("month"), func.coalesce(inc, 0).label("income"),
        func.coalesce(exp, 0).label("expenses")).where(*conditions(user_id, start_date, end_date))
        .group_by("year", "month").order_by("year", "month")).mappings().all()


def budget_status(db: Session, user_id: UUID, start_date: date | None, end_date: date | None):
    spent = func.coalesce(func.sum(case((Transaction.transaction_type == TransactionType.expense, Transaction.amount), else_=0)), 0)
    transaction_filters = []
    if start_date:
        transaction_filters.append(Transaction.transaction_date >= start_date)
    if end_date:
        transaction_filters.append(Transaction.transaction_date <= end_date)
    join_conditions = [Transaction.category_id == Budget.category_id, Transaction.user_id == user_id,
        extract("month", Transaction.transaction_date) == Budget.month,
        extract("year", Transaction.transaction_date) == Budget.year, *transaction_filters]
    rows = db.execute(select(Budget, Category.name, spent).join(Category, Budget.category_id == Category.id)
        .outerjoin(Transaction, and_(*join_conditions))
        .where(Budget.user_id == user_id)
        .group_by(Budget.id, Category.name)).all()
    result = []
    for budget, name, amount_spent in rows:
        amount_spent = Decimal(amount_spent)
        result.append({"budget_id": budget.id, "category_id": budget.category_id, "category_name": name,
            "budget_amount": budget.amount, "amount_spent": amount_spent, "remaining_amount": budget.amount - amount_spent,
            "percentage_used": amount_spent / budget.amount * 100, "exceeded": amount_spent > budget.amount})
    return result
