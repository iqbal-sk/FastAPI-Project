from datetime import datetime
from enum import Enum
from typing import Optional

from sqlmodel import SQLModel, Field


class ExpenseCategory(str, Enum):
    FOOD = "FOOD"
    RENT = "RENT"
    TRAVEL = "TRAVEL"
    OTHER = "OTHER"


class Expense(SQLModel, table=True):
    __tablename__ = "expenses"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    amount: float
    currency: str = Field(default="USD")
    category: ExpenseCategory
    note: Optional[str] = None
    spent_at: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)

