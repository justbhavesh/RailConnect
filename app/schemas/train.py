from pydantic import BaseModel, Field


class TrainCreate(BaseModel):
    train_number: str
    train_name: str
    source: str
    destination: str
    departure_time: str
    arrival_time: str
    fare: float = Field(gt=0)
    total_seats: int = Field(gt=0)


class TrainRead(BaseModel):
    id: int
    train_number: str
    train_name: str
    source: str
    destination: str
    departure_time: str
    arrival_time: str
    fare: float
    total_seats: int
    available_seats: int