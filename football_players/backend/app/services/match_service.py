"""
Match service for match-related business logic.
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
import json
from app.models.match import Match, MatchPlayer, MatchStatus
from app.models.venue import Venue
from app.models.user import User
from app.schemas.match import MatchCreate, MatchResponse, MatchPlayerInfo


class MatchService:
    """Service for match-related business logic."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_match(
        self,
        match_data: MatchCreate,
        creator_id: int,
        tenant_id: int  # CRITICAL: Tenant isolation
    ) -> Match:
        """
        Create a new match.
        
        Args:
            match_data: Match creation data
            creator_id: ID of the user creating the match
        
        Returns:
            Created Match object
        
        Raises:
            ValueError: If venue not found
        """
        # Validate venue if provided (within tenant)
        if match_data.venue_id:
            venue = self.db.query(Venue).filter(
                Venue.id == match_data.venue_id,
                Venue.tenant_id == tenant_id  # CRITICAL: Filter by tenant
            ).first()
            if not venue:
                raise ValueError("Venue not found")
        
        # Create match
        match = Match(
            tenant_id=tenant_id,  # CRITICAL: Set tenant_id
            creator_id=creator_id,
            venue_id=match_data.venue_id,
            city=match_data.city,
            location=json.dumps({
                "lat": match_data.location.lat,
                "lng": match_data.location.lng
            }),
            date_time=match_data.date_time,
            required_players=match_data.required_players,
            status=MatchStatus.OPEN
        )
        
        self.db.add(match)
        self.db.commit()
        self.db.refresh(match)
        
        # Add creator as first player
        match_player = MatchPlayer(
            match_id=match.id,
            user_id=creator_id
        )
        self.db.add(match_player)
        self.db.commit()
        
        return match
    
    def get_match_by_id(self, match_id: int, tenant_id: int) -> Optional[Match]:
        """
        Get match by ID (within tenant).
        
        Args:
            match_id: Match ID
            tenant_id: Tenant ID (CRITICAL: from authenticated context)
        
        Returns:
            Match object if found, None otherwise
        """
        return self.db.query(Match).filter(
            Match.id == match_id,
            Match.tenant_id == tenant_id  # CRITICAL: Filter by tenant
        ).first()
    
    def list_matches(self, tenant_id: int, city: Optional[str] = None) -> List[Match]:
        """
        List matches (within tenant), optionally filtered by city.
        
        Args:
            tenant_id: Tenant ID (CRITICAL: from authenticated context)
            city: Optional city filter
        
        Returns:
            List of Match objects
        """
        query = self.db.query(Match).filter(
            Match.tenant_id == tenant_id  # CRITICAL: Filter by tenant
        )
        
        if city:
            query = query.filter(Match.city.ilike(f"%{city}%"))
        
        return query.order_by(Match.date_time.asc()).all()
    
    def join_match(self, match_id: int, user_id: int, tenant_id: int) -> MatchPlayer:
        """
        Join a match (within tenant).
        
        Args:
            match_id: Match ID
            user_id: User ID joining the match
            tenant_id: Tenant ID (CRITICAL: from authenticated context)
        
        Returns:
            MatchPlayer object
        
        Raises:
            ValueError: If match not found, full, or already joined
        """
        match = self.get_match_by_id(match_id, tenant_id)
        if not match:
            raise ValueError("Match not found")
        
        if match.status != MatchStatus.OPEN:
            raise ValueError("Match is not open for joining")
        
        # Check if already joined
        existing = self.db.query(MatchPlayer).filter(
            and_(
                MatchPlayer.match_id == match_id,
                MatchPlayer.user_id == user_id
            )
        ).first()
        
        if existing:
            raise ValueError("Already joined this match")
        
        # Check if match is full
        current_players = self.db.query(MatchPlayer).filter(
            MatchPlayer.match_id == match_id
        ).count()
        
        if current_players >= match.required_players:
            match.status = MatchStatus.FULL
            self.db.commit()
            raise ValueError("Match is already full")
        
        # Join match
        match_player = MatchPlayer(match_id=match_id, user_id=user_id)
        self.db.add(match_player)
        
        # Check if now full
        new_count = current_players + 1
        if new_count >= match.required_players:
            match.status = MatchStatus.FULL
        
        self.db.commit()
        self.db.refresh(match_player)
        
        return match_player
    
    def complete_match(self, match_id: int, creator_id: int, tenant_id: int) -> Match:
        """
        Mark match as completed (within tenant).
        
        Args:
            match_id: Match ID
            creator_id: ID of the user completing (must be creator)
            tenant_id: Tenant ID (CRITICAL: from authenticated context)
        
        Returns:
            Updated Match object
        
        Raises:
            ValueError: If match not found, not creator, or already completed
        """
        match = self.get_match_by_id(match_id, tenant_id)
        if not match:
            raise ValueError("Match not found")
        
        # Only creator can complete
        if match.creator_id != creator_id:
            raise ValueError("Only match creator can complete the match")
        
        if match.status == MatchStatus.COMPLETED:
            raise ValueError("Match is already completed")
        
        match.status = MatchStatus.COMPLETED
        self.db.commit()
        self.db.refresh(match)
        
        return match
    
    def to_response(self, match: Match, tenant_id: int) -> MatchResponse:
        """
        Convert Match model to MatchResponse schema (within tenant).
        
        Args:
            match: Match model object
            tenant_id: Tenant ID (CRITICAL: from authenticated context)
        
        Returns:
            MatchResponse object
        """
        # Get creator (within tenant)
        creator = self.db.query(User).filter(
            User.id == match.creator_id,
            User.tenant_id == tenant_id  # CRITICAL: Filter by tenant
        ).first()
        
        # Get venue if exists (within tenant)
        venue = None
        venue_name = None
        if match.venue_id:
            venue = self.db.query(Venue).filter(
                Venue.id == match.venue_id,
                Venue.tenant_id == tenant_id  # CRITICAL: Filter by tenant
            ).first()
            venue_name = venue.name if venue else None
        
        # Get players (within tenant)
        match_players = self.db.query(MatchPlayer).filter(
            MatchPlayer.match_id == match.id
        ).all()
        
        players = []
        for mp in match_players:
            user = self.db.query(User).filter(
                User.id == mp.user_id,
                User.tenant_id == tenant_id  # CRITICAL: Filter by tenant
            ).first()
            if user:  # Only add if user exists in tenant
                players.append(MatchPlayerInfo(
                    user_id=user.id,
                    name=user.name,
                    joined_at=mp.joined_at
                ))
        
        # Parse location
        location_data = json.loads(match.location)
        
        return MatchResponse(
            id=match.id,
            creator_id=match.creator_id,
            creator_name=creator.name if creator else "",
            venue_id=match.venue_id,
            venue_name=venue_name,
            city=match.city,
            location={"lat": location_data["lat"], "lng": location_data["lng"]},
            date_time=match.date_time,
            required_players=match.required_players,
            status=match.status,
            current_players=len(players),
            players=players,
            created_at=match.created_at
        )
