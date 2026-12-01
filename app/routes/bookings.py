import secrets

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select, update

from app.database import get_session
from app.models.booking import Booking
from app.models.train import Train
from app.models.user import User
from app.routes.dependencies import get_current_user
from app.schemas.booking import BookingCreate

router = APIRouter(prefix="/bookings", tags=["Bookings"])


@router.post("/")
def book_ticket(
    booking_data: BookingCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    train = session.get(Train, booking_data.train_id)

    if train is None:
        raise HTTPException(status_code=404, detail="Train not found")

    result = session.exec(
        update(Train)
        .where(
            Train.id == booking_data.train_id,
            Train.available_seats >= booking_data.seats_booked,
        )
        .values(
            available_seats=Train.available_seats - booking_data.seats_booked
        )
    )

    if result.rowcount == 0:
        raise HTTPException(
            status_code=400,
            detail="Not enough seats available",
        )

    booking = Booking(
        pnr=secrets.token_hex(4).upper(),
        user_id=current_user.id,
        train_id=train.id,
        seats_booked=booking_data.seats_booked,
    )

    session.add(booking)
    session.commit()
    session.refresh(booking)

    return booking


@router.get("/")
def get_my_bookings(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    bookings = session.exec(
        select(Booking).where(Booking.user_id == current_user.id)
    ).all()

    return bookings


@router.delete("/{booking_id}")
def cancel_booking(
    booking_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    booking = session.get(Booking, booking_id)

    if booking is None:
        raise HTTPException(status_code=404, detail="Booking not found")

    if booking.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You can cancel only your own booking",
        )

    if booking.booking_status == "cancelled":
        raise HTTPException(status_code=400, detail="Booking already cancelled")

    train = session.get(Train, booking.train_id)

    if train is None:
        raise HTTPException(status_code=404, detail="Train not found")

    train.available_seats += booking.seats_booked
    booking.booking_status = "cancelled"

    session.add(train)
    session.add(booking)
    session.commit()
    session.refresh(booking)

    return booking