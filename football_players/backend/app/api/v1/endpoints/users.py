from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.v1.dependencies import get_current_user, get_current_tenant
from app.models.user import User
from app.models.tenant import Tenant
from app.services.user_service import UserService
from app.schemas.user import UserResponse

router = APIRouter()

@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user)
):
    """Get current user profile."""
    return UserResponse(
        id=current_user.id,
        name=current_user.name,
        email=current_user.email,
        city=current_user.city,
        avg_rating=current_user.avg_rating,
        matches_count=current_user.matches_count,
        created_at=current_user.created_at
    )

@router.get("/{user_id}", response_model=UserResponse)
async def get_user_profile(
    user_id: int,
    current_tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Get user profile by ID."""
    service = UserService(db)
    user = service.get_user_by_id(user_id, current_tenant.id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return UserResponse(
        id=user.id,
        name=user.name,
        email=user.email,
        city=user.city,
        avg_rating=user.avg_rating,
        matches_count=user.matches_count,
        created_at=user.created_at
    )

