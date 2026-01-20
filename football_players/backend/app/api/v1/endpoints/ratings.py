from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.core.database import get_db
from app.api.v1.dependencies import get_current_user
from app.models.user import User
from app.models.match import Match, MatchPlayer, MatchStatus
from app.models.rating import Rating
from app.schemas.rating import RatingCreate, RatingResponse
from typing import List

router = APIRouter()

@router.post("", response_model=RatingResponse, status_code=status.HTTP_201_CREATED)
async def create_rating(
    rating_data: RatingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Validate match exists
    match = db.query(Match).filter(Match.id == rating_data.match_id).first()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found"
        )
    
    # Check match status is COMPLETED
    if match.status != MatchStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only rate players after match is completed"
        )
    
    # Check both users joined the match
    from_user_joined = db.query(MatchPlayer).filter(
        and_(
            MatchPlayer.match_id == rating_data.match_id,
            MatchPlayer.user_id == current_user.id
        )
    ).first()
    
    to_user_joined = db.query(MatchPlayer).filter(
        and_(
            MatchPlayer.match_id == rating_data.match_id,
            MatchPlayer.user_id == rating_data.to_user_id
        )
    ).first()
    
    if not from_user_joined or not to_user_joined:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Both users must have joined the match"
        )
    
    # Prevent self-rating
    if current_user.id == rating_data.to_user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot rate yourself"
        )
    
    # Check for duplicate rating
    existing = db.query(Rating).filter(
        and_(
            Rating.match_id == rating_data.match_id,
            Rating.from_user_id == current_user.id,
            Rating.to_user_id == rating_data.to_user_id
        )
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already rated this player for this match"
        )
    
    # Validate stars
    if rating_data.stars < 1 or rating_data.stars > 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Stars must be between 1 and 5"
        )
    
    # Create rating
    rating = Rating(
        match_id=rating_data.match_id,
        from_user_id=current_user.id,
        to_user_id=rating_data.to_user_id,
        stars=rating_data.stars
    )
    db.add(rating)
    db.commit()
    db.refresh(rating)
    
    # Update average rating for to_user (asynchronously in production)
    _update_user_rating(rating_data.to_user_id, db)
    
    # Get user names for response
    to_user = db.query(User).filter(User.id == rating_data.to_user_id).first()
    
    return RatingResponse(
        id=rating.id,
        match_id=rating.match_id,
        from_user_id=rating.from_user_id,
        from_user_name=current_user.name,
        to_user_id=rating.to_user_id,
        to_user_name=to_user.name,
        stars=rating.stars,
        created_at=rating.created_at
    )

@router.get("/users/{user_id}", response_model=List[RatingResponse])
async def get_user_ratings(
    user_id: int,
    db: Session = Depends(get_db)
):
    ratings = db.query(Rating).filter(Rating.to_user_id == user_id).order_by(Rating.created_at.desc()).all()
    
    result = []
    for rating in ratings:
        from_user = db.query(User).filter(User.id == rating.from_user_id).first()
        to_user = db.query(User).filter(User.id == rating.to_user_id).first()
        result.append(RatingResponse(
            id=rating.id,
            match_id=rating.match_id,
            from_user_id=rating.from_user_id,
            from_user_name=from_user.name,
            to_user_id=rating.to_user_id,
            to_user_name=to_user.name,
            stars=rating.stars,
            created_at=rating.created_at
        ))
    
    return result

def _update_user_rating(user_id: int, db: Session):
    """Update user's average rating and matches count"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return
    
    # Get all ratings for this user
    ratings = db.query(Rating).filter(Rating.to_user_id == user_id).all()
    
    if ratings:
        avg_rating = sum(r.stars for r in ratings) / len(ratings)
        user.avg_rating = round(avg_rating, 2)
    else:
        user.avg_rating = 0.0
    
    # Update matches count
    matches_count = db.query(MatchPlayer).filter(MatchPlayer.user_id == user_id).count()
    user.matches_count = matches_count
    
    db.commit()

