from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.entities import TransactionType


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)


class UserOut(ORMModel):
    id: UUID
    name: str
    email: str
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=80)


class CategoryOut(ORMModel):
    id: UUID
    user_id: UUID
    name: str
    created_at: datetime


class TransactionCreate(BaseModel):
    category_id: UUID
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    transaction_type: TransactionType
    description: str | None = Field(default=None, max_length=500)
    transaction_date: date


class TransactionOut(ORMModel):
    id: UUID
    user_id: UUID
    category_id: UUID
    amount: Decimal
    transaction_type: TransactionType
    description: str | None
    transaction_date: date
    created_at: datetime
    updated_at: datetime


class BudgetCreate(BaseModel):
    category_id: UUID
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    month: int = Field(ge=1, le=12)
    year: int = Field(ge=2000, le=2200)


class BudgetOut(ORMModel):
    id: UUID
    user_id: UUID
    category_id: UUID
    amount: Decimal
    month: int
    year: int
    created_at: datetime
    updated_at: datetime


class Page(BaseModel):
    items: list
    limit: int
    offset: int
