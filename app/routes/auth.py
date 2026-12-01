from datetime import datetime, timedelta, timezone

import bcrypt
from fastapi import APIRouter, Depends, HTTPException
from jose import jwt, JWTError
from sqlmodel import Session, select

from app.database import get_session
from app.models.user import User
from app.schemas.user import (
    UserCreate,
    UserRead,
    UserLogin,
    ForgotPasswordRequest,
    ResetPasswordRequest,
)
from app.services.auth import create_access_token, SECRET_KEY, ALGORITHM
from app.routes.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserRead)
def register_user(
    user_data: UserCreate,
    session: Session = Depends(get_session),
):
    existing_user = session.exec(
        select(User).where(User.email == user_data.email)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered",
        )

    hashed_password = bcrypt.hashpw(
        user_data.password.encode("utf-8"),
        bcrypt.gensalt(),
    ).decode("utf-8")

    new_user = User(
        name=user_data.name,
        email=user_data.email,
        hashed_password=hashed_password,
    )

    session.add(new_user)
    session.commit()
    session.refresh(new_user)

    return new_user


@router.post("/login")
def login_user(
    login_data: UserLogin,
    session: Session = Depends(get_session),
):
    existing_user = session.exec(
        select(User).where(User.email == login_data.email)
    ).first()

    if not existing_user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    password_is_valid = bcrypt.checkpw(
        login_data.password.encode("utf-8"),
        existing_user.hashed_password.encode("utf-8"),
    )

    if not password_is_valid:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    access_token = create_access_token(existing_user.id)

    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": existing_user.id,
    }


@router.get("/me")
def get_my_profile(
    current_user: User = Depends(get_current_user),
):
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "role": current_user.role,
    }


@router.post("/logout")
def logout_user():
    return {
        "message": "Logout successful. Please remove your access token."
    }


@router.post("/forgot-password")
def forgot_password(
    request: ForgotPasswordRequest,
    session: Session = Depends(get_session),
):
    existing_user = session.exec(
        select(User).where(User.email == request.email)
    ).first()

    if not existing_user:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    expire = datetime.now(timezone.utc) + timedelta(minutes=15)

    reset_token = jwt.encode(
        {
            "sub": existing_user.email,
            "purpose": "password_reset",
            "exp": expire,
        },
        SECRET_KEY,
        algorithm=ALGORITHM,
    )

    return {
        "message": "Password reset token created",
        "reset_token": reset_token,
    }


@router.post("/reset-password")
def reset_password(
    request: ResetPasswordRequest,
    session: Session = Depends(get_session),
):
    try:
        payload = jwt.decode(
            request.reset_token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
        )

        if payload.get("purpose") != "password_reset":
            raise HTTPException(
                status_code=400,
                detail="Invalid reset token",
            )

        token_email = payload.get("sub")

        if token_email != request.email:
            raise HTTPException(
                status_code=400,
                detail="Email does not match token",
            )

    except JWTError:
        raise HTTPException(
            status_code=400,
            detail="Reset token is invalid or expired",
        )

    existing_user = session.exec(
        select(User).where(User.email == request.email)
    ).first()

    if not existing_user:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    existing_user.hashed_password = bcrypt.hashpw(
        request.new_password.encode("utf-8"),
        bcrypt.gensalt(),
    ).decode("utf-8")

    session.add(existing_user)
    session.commit()

    return {"message": "Password reset successful"}