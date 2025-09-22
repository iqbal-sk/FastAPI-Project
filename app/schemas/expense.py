from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class ExpenseBase(BaseModel):
    amount: float = Field(gt=0)
    currency: str = "USD"
    category: str
    note: Optional[str] = None
    spent_at: datetime

    @field_validator("category")
    @classmethod
    def validate_category(cls, v: str) -> str:
        allowed = {"FOOD", "RENT", "TRAVEL", "OTHER"}
        if v not in allowed:
            raise ValueError(f"category must be one of {sorted(allowed)}")
        return v


class ExpenseCreate(ExpenseBase):
    pass


class ExpenseRead(ExpenseBase):
    id: int
    user_id: int
    created_at: datetime


class ExpenseUpdate(BaseModel):
    amount: Optional[float] = Field(default=None, gt=0)
    currency: Optional[str] = None
    category: Optional[str] = None
    note: Optional[str] = None
    spent_at: Optional[datetime] = None

