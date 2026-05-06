from fastapi import APIRouter, Depends
from app.schemas.user import UserResponse
from app.models.user import User
from app.core.dependencies import get_current_active_user

router = APIRouter()

@router.get("/me", response_model=UserResponse)
async def get_my_profile(current_user: User = Depends(get_current_active_user)):
    return current_user

@router.get("/me/status")
async def get_my_status(current_user: User = Depends(get_current_active_user)):
    return {
        "email": current_user.email,
        "is_active": current_user.is_active,
        "member_since": current_user.created_at
    }