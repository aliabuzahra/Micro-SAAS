from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.v1.dependencies import get_current_user, get_current_tenant
from app.models.user import User
from app.models.tenant import Tenant
from app.services.rating_service import RatingService
from app.schemas.rating import RatingCreate, RatingResponse
from typing import List

router = APIRouter()

@router.post("", response_model=RatingResponse, status_code=status.HTTP_201_CREATED)
async def create_rating(
    rating_data: RatingCreate,
    current_user: User = Depends(get_current_user),
    current_tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Create a new rating."""
    service = RatingService(db)
    try:
        rating = service.create_rating(rating_data, current_user.id, current_tenant.id)
        return service.to_response(rating, current_tenant.id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND if str(e) == "Match not found" else status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get("/users/{user_id}", response_model=List[RatingResponse])
async def get_user_ratings(
    user_id: int,
    current_tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Get all ratings for a user."""
    service = RatingService(db)
    ratings = service.get_user_ratings(user_id, current_tenant.id)
    return [service.to_response(rating, current_tenant.id) for rating in ratings]

