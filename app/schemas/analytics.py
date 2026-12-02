from decimal import Decimal

from pydantic import BaseModel


class Summary(BaseModel):
    total_income: Decimal
    total_expenses: Decimal
    balance: Decimal
    transaction_count: int


class CategoryBreakdown(BaseModel):
    category_id: str
    category_name: str
    total: Decimal


class MonthlyTotal(BaseModel):
    year: int
    month: int
    income: Decimal
    expenses: Decimal


class BudgetStatus(BaseModel):
    budget_id: str
    category_id: str
    category_name: str
    budget_amount: Decimal
    amount_spent: Decimal
    remaining_amount: Decimal
    percentage_used: Decimal
    exceeded: bool

