from typing import Optional
from datetime import date
from sqlmodel import Field, SQLModel

class Record(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    amount: float
    type: str
    category: str
    transaction_date: date
    description: Optional[str] = None
    uid: int = Field(foreign_key="user.id")
