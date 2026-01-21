"""
Rating service for rating-related business logic.
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List
from app.models.rating import Rating
from app.models.match import Match, MatchPlayer, MatchStatus
from app.models.user import User
from app.schemas.rating import RatingCreate, RatingResponse


class RatingService:
    """Service for rating-related business logic."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_rating(
        self,
        rating_data: RatingCreate,
        from_user_id: int,
        tenant_id: int
    ) -> Rating:
        """
        Create a new rating.
        
        Args:
            rating_data: Rating creation data
            from_user_id: ID of the user giving the rating
            tenant_id: Tenant ID (CRITICAL: from authenticated context)
        
        Returns:
            Created Rating object
        
        Raises:
            ValueError: If validation fails
        """
        # Validate from user belongs to tenant
        from_user = self.db.query(User).filter(
            User.id == from_user_id,
            User.tenant_id == tenant_id
        ).first()
        if not from_user:
            raise ValueError("User not found")

        # Validate to user belongs to tenant
        to_user = self.db.query(User).filter(
            User.id == rating_data.to_user_id,
            User.tenant_id == tenant_id
        ).first()
        if not to_user:
            raise ValueError("User not found")

        # Validate match exists
        match = self.db.query(Match).filter(
            Match.id == rating_data.match_id,
            Match.tenant_id == tenant_id  # CRITICAL: Filter by tenant
        ).first()
        if not match:
            raise ValueError("Match not found")
        
        # Check match status is COMPLETED
        if match.status != MatchStatus.COMPLETED:
            raise ValueError("Can only rate players after match is completed")
        
        # Check both users joined the match
        from_user_joined = self.db.query(MatchPlayer).filter(
            and_(
                MatchPlayer.match_id == rating_data.match_id,
                MatchPlayer.user_id == from_user_id
            )
        ).first()
        
        to_user_joined = self.db.query(MatchPlayer).filter(
            and_(
                MatchPlayer.match_id == rating_data.match_id,
                MatchPlayer.user_id == rating_data.to_user_id
            )
        ).first()
        
        if not from_user_joined or not to_user_joined:
            raise ValueError("Both users must have joined the match")
        
        # Prevent self-rating
        if from_user_id == rating_data.to_user_id:
            raise ValueError("Cannot rate yourself")
        
        # Check for duplicate rating
        existing = self.db.query(Rating).filter(
            and_(
                Rating.match_id == rating_data.match_id,
                Rating.tenant_id == tenant_id,
                Rating.from_user_id == from_user_id,
                Rating.to_user_id == rating_data.to_user_id
            )
        ).first()
        
        if existing:
            raise ValueError("Already rated this player for this match")
        
        # Validate stars
        if rating_data.stars < 1 or rating_data.stars > 5:
            raise ValueError("Stars must be between 1 and 5")
        
        # Create rating
        rating = Rating(
            tenant_id=tenant_id,
            match_id=rating_data.match_id,
            from_user_id=from_user_id,
            to_user_id=rating_data.to_user_id,
            stars=rating_data.stars
        )
        self.db.add(rating)
        self.db.commit()
        self.db.refresh(rating)
        
        # Update average rating for to_user
        self._update_user_rating(rating_data.to_user_id, tenant_id)
        
        return rating
    
    def get_user_ratings(self, user_id: int, tenant_id: int) -> List[Rating]:
        """
        Get all ratings for a user.
        
        Args:
            user_id: User ID
            tenant_id: Tenant ID (CRITICAL: from authenticated context)
        
        Returns:
            List of Rating objects
        """
        return self.db.query(Rating).filter(
            Rating.to_user_id == user_id,
            Rating.tenant_id == tenant_id  # CRITICAL: Filter by tenant
        ).order_by(Rating.created_at.desc()).all()
    
    def to_response(self, rating: Rating, tenant_id: int) -> RatingResponse:
        """
        Convert Rating model to RatingResponse schema.
        
        Args:
            rating: Rating model object
            tenant_id: Tenant ID (CRITICAL: from authenticated context)
        
        Returns:
            RatingResponse object
        """
        from_user = self.db.query(User).filter(
            User.id == rating.from_user_id,
            User.tenant_id == tenant_id
        ).first()
        to_user = self.db.query(User).filter(
            User.id == rating.to_user_id,
            User.tenant_id == tenant_id
        ).first()
        
        return RatingResponse(
            id=rating.id,
            match_id=rating.match_id,
            from_user_id=rating.from_user_id,
            from_user_name=from_user.name if from_user else "",
            to_user_id=rating.to_user_id,
            to_user_name=to_user.name if to_user else "",
            stars=rating.stars,
            created_at=rating.created_at
        )
    
    def _update_user_rating(self, user_id: int, tenant_id: int) -> None:
        """
        Update user's average rating and matches count.
        
        Args:
            user_id: User ID
            tenant_id: Tenant ID (CRITICAL: from authenticated context)
        """
        user = self.db.query(User).filter(
            User.id == user_id,
            User.tenant_id == tenant_id
        ).first()
        if not user:
            return
        
        # Get all ratings for this user
        ratings = self.db.query(Rating).filter(
            Rating.to_user_id == user_id,
            Rating.tenant_id == tenant_id
        ).all()
        
        if ratings:
            avg_rating = sum(r.stars for r in ratings) / len(ratings)
            user.avg_rating = round(avg_rating, 2)
        else:
            user.avg_rating = 0.0
        
        # Update matches count
        matches_count = self.db.query(MatchPlayer).join(
            Match, MatchPlayer.match_id == Match.id
        ).filter(
            MatchPlayer.user_id == user_id,
            Match.tenant_id == tenant_id
        ).count()
        user.matches_count = matches_count
        
        self.db.commit()
