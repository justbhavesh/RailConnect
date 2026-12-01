from fastapi import APIRouter, Depends
from sqlmodel import Session, select


from app.database import get_session
from app.models.train import Train
from app.models.user import User
from app.schemas.train import TrainCreate 

from app.routes.dependencies import get_admin_user  #adding this import to use the get_admin_user dependency for admin-only routes

router = APIRouter(prefix="/trains", tags=["Trains"])


@router.post("/")
def add_train(
    train_data: TrainCreate,
    session: Session = Depends(get_session),
    admin_user: User = Depends(get_admin_user),
):
    train = Train(
        **train_data.model_dump(),
        available_seats=train_data.total_seats,
    )

    session.add(train)
    session.commit()
    session.refresh(train)

    return train


@router.get("/")
def get_trains(session: Session = Depends(get_session)):
    trains = session.exec(select(Train)).all()
    return trains

@router.get("/search")
def search_trains(
    source: str,
    destination: str,
    session: Session = Depends(get_session),
):
    trains = session.exec(
        select(Train).where(
            Train.source == source,
            Train.destination == destination,
        )
    ).all()

    return trains