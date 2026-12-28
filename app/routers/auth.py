
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.user import (
    UserCreate,
    UserResponse,
    UserLogin,
    TokenResponse
)

from app.services import auth_service
from app.rate_limiter.limiter import rate_limit


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# 1. Register user: No authenticated-user rate limiter
@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    try:
        return auth_service.register_user(
            db,
            user_data.name,
            user_data.email,
            user_data.password
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )


# 2. Login user: No authenticated-user rate limiter
@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    user_data: UserLogin,
    db: Session = Depends(get_db)
):
    try:
        return auth_service.login_user(
            db,
            user_data.email,
            user_data.password
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"}
        )


# 3. Get personal profile: Authenticated user + Rate limiting
@router.get(
    "/me",
    dependencies=[Depends(rate_limit)]
)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email
    }
