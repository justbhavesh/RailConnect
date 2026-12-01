from datetime import datetime, timezone
from typing import Optional

from sqlmodel import SQLModel, Field


class Booking(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    pnr: str = Field(index=True, unique=True)

    user_id: int = Field(foreign_key="user.id")
    train_id: int = Field(foreign_key="train.id")

    seats_booked: int = Field(gt=0)
    booking_status: str = Field(default="confirmed")
    booking_time: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
