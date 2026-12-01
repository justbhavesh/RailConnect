from pydantic import BaseModel, Field


class BookingCreate(BaseModel):
    train_id: int
    seats_booked: int = Field(gt=0)


class BookingRead(BaseModel):
    id: int
    pnr: str
    user_id: int
    train_id: int
    seats_booked: int
    booking_status: str