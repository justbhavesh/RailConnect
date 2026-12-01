from fastapi import FastAPI

from app.database import create_db_and_tables
from app.models import user, train, booking

from app.routes.trains import router as trains_router 

from app.routes.auth import router as auth_router 
from app.routes.bookings import router as bookings_router   #adding this import to include the bookings router in the main app

app = FastAPI(
    title="RailConnect API",
    description="Railway Booking Backend",
    version="1.0.0",
)

create_db_and_tables()
app.include_router(trains_router) 
app.include_router(auth_router)     
app.include_router(bookings_router)   #adding bookings router to the main app
@app.get("/")
def home():
    return {"message": "Welcome to RailConnect API"}