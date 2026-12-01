# RailConnect Backend

A railway reservation backend built using FastAPI, SQLModel, and SQLite.

## Features
- User registration and login with JWT authentication
- Role-based access for passengers and admins
- Add and search trains
- Book seats and generate booking details/PNR
- Cancel bookings and restore available seats
- Forgot-password and reset-password endpoints

## Tech Stack
- Python
- FastAPI
- SQLModel
- SQLite
- JWT
- bcrypt

## Setup
1. Clone the repository.
2. Create and activate a virtual environment.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Start the server:
   ```bash
   uvicorn app.main:app --reload
   ```
5. Open `http://127.0.0.1:8000/docs` to use Swagger.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/trains/` | List trains |
| POST | `/trains/` | Add a train |
| GET | `/trains/search` | Search trains |
| POST | `/auth/register` | Register |
| POST | `/auth/login` | Login |
| GET | `/auth/me` | Get current user |
| POST | `/auth/logout` | Logout |
| POST | `/auth/forgot-password` | Request password reset |
| POST | `/auth/reset-password` | Reset password |
| GET | `/bookings/` | List bookings |
| POST | `/bookings/` | Create booking |
| DELETE | `/bookings/{booking_id}` | Cancel booking |

## Documentation
Interactive API documentation is available at `/docs`.