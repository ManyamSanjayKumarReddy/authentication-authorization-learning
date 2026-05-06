from fastapi import APIRouter, HTTPException, status
from datetime import timedelta
from app.schemas.user import *
from app.models.user import User
from app.core.security import hash_password, verify_password, create_access_token
from app.config import get_settings

settings = get_settings()
router = APIRouter()

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegister):
    existing_user = await User.get_or_none(email=user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email Already registered"
        )

    user = await User.create(
        email = user_data.email,
        hashed_password = hash_password(user_data.password)
    )

    return user

@router.post("/login", response_model=Token)
async def login(user_data: UserLogin):
    user = await User.get_or_none(email=user_data.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User Not Found"
        )

    if not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    access_token = create_access_token(
        data = {"sub": user.email},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    return {"access_token": access_token, "token_type": "bearer"}

