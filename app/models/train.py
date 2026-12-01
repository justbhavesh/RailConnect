from typing import Optional
from sqlmodel import SQLModel, Field


class Train(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    train_number: str = Field(index=True, unique=True)
    train_name: str
    source: str
    destination: str
    departure_time: str
    arrival_time: str
    fare: float
    total_seats: int
    available_seats: int