"""
Venue service for venue-related business logic.
"""
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
import json
from app.models.venue import Venue
from app.models.match import Match
from app.models.match import MatchPlayer
from app.schemas.venue import VenueCreate, VenueResponse, VenueStats


class VenueService:
    """Service for venue-related business logic."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_venue(self, venue_data: VenueCreate, tenant_id: int) -> Venue:
        """
        Create a new venue.
        
        Args:
            venue_data: Venue creation data
            tenant_id: Tenant ID (CRITICAL: from authenticated context)
        
        Returns:
            Created Venue object
        """
        venue = Venue(
            tenant_id=tenant_id,  # CRITICAL: Set tenant_id
            name=venue_data.name,
            city=venue_data.city,
            location=json.dumps({
                "lat": venue_data.location.lat,
                "lng": venue_data.location.lng
            }),
            is_active=True
        )
        
        self.db.add(venue)
        self.db.commit()
        self.db.refresh(venue)
        
        return venue
    
    def get_venue_by_id(self, venue_id: int, tenant_id: int) -> Optional[Venue]:
        """
        Get venue by ID.
        
        Args:
            venue_id: Venue ID
            tenant_id: Tenant ID (CRITICAL: from authenticated context)
        
        Returns:
            Venue object if found, None otherwise
        """
        return self.db.query(Venue).filter(
            Venue.id == venue_id,
            Venue.tenant_id == tenant_id  # CRITICAL: Filter by tenant
        ).first()
    
    def get_venue_stats(self, venue_id: int, tenant_id: int) -> VenueStats:
        """
        Get venue statistics.
        
        Args:
            venue_id: Venue ID
            tenant_id: Tenant ID (CRITICAL: from authenticated context)
        
        Returns:
            VenueStats object
        
        Raises:
            ValueError: If venue not found
        """
        venue = self.get_venue_by_id(venue_id, tenant_id)
        if not venue:
            raise ValueError("Venue not found")
        
        # Total matches
        total_matches = self.db.query(Match).filter(
            Match.venue_id == venue_id,
            Match.tenant_id == tenant_id  # CRITICAL: Filter by tenant
        ).count()
        
        # Total unique players
        total_players = self.db.query(
            func.count(func.distinct(MatchPlayer.user_id))
        ).join(
            Match, MatchPlayer.match_id == Match.id
        ).filter(
            Match.venue_id == venue_id,
            Match.tenant_id == tenant_id  # CRITICAL: Filter by tenant
        ).scalar() or 0
        
        # Peak times (by hour)
        matches = self.db.query(Match).filter(
            Match.venue_id == venue_id,
            Match.tenant_id == tenant_id  # CRITICAL: Filter by tenant
        ).all()
        hour_counts = {}
        for match in matches:
            hour = match.date_time.hour
            hour_counts[hour] = hour_counts.get(hour, 0) + 1
        
        peak_times = [
            {"hour": hour, "count": count}
            for hour, count in sorted(hour_counts.items())
        ]
        
        return VenueStats(
            venue_id=venue.id,
            venue_name=venue.name,
            total_matches=total_matches,
            total_players=total_players,
            peak_times=peak_times
        )
    
    def to_response(self, venue: Venue) -> VenueResponse:
        """
        Convert Venue model to VenueResponse schema.
        
        Args:
            venue: Venue model object
        
        Returns:
            VenueResponse object
        """
        location_data = json.loads(venue.location)
        
        return VenueResponse(
            id=venue.id,
            name=venue.name,
            city=venue.city,
            location={"lat": location_data["lat"], "lng": location_data["lng"]},
            is_active=venue.is_active
        )
