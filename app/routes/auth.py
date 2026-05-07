from fastapi import APIRouter, HTTPException, status
from datetime import timedelta, datetime, timezone
from app.schemas.user import *
from app.models.user import User, UserRole
from app.models.refresh_tokens import RefreshToken
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token, is_refresh_token_expired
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
        hashed_password = hash_password(user_data.password),
        role=UserRole.USER
    )

    return user

@router.post("/login", response_model=TokenPair)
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
        data = {"sub": user.email, "role": user.role.value},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    refresh_token_str = create_refresh_token()
    expires_at = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

    await RefreshToken.create(
        token=refresh_token_str,
        user=user,
        expires_at=expires_at
    )

    return {"access_token": access_token, "token_type": "bearer", "refresh_token": refresh_token_str}

@router.post("/refresh", response_model=AccessTokenResponse)
async def refresh(request: RefreshTokenRequest):
    token_record = await RefreshToken.get_or_none(token = request.refresh_token).prefetch_related("user")

    if token_record is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    if token_record.is_revoked:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has been revoked"
        )

    if is_refresh_token_expired(token_record.expires_at):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has expired"
        )

    access_token = create_access_token(
        data={"sub": token_record.user.email, "role": token_record.user.role.value},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(request: RefreshTokenRequest):
    token_record = await RefreshToken.get_or_none(token=request.refresh_token)

    if token_record is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    token_record.is_revoked = True
    await token_record.save()

    return {"message" : "Successfully Logged Out"}


