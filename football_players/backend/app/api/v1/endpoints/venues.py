from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from app.core.database import get_db
from app.models.venue import Venue
from app.models.match import Match
from app.models.match import MatchPlayer
from app.schemas.venue import VenueCreate, VenueResponse, VenueStats
import json
from typing import List

router = APIRouter()

@router.post("", response_model=VenueResponse, status_code=status.HTTP_201_CREATED)
async def create_venue(
    venue_data: VenueCreate,
    db: Session = Depends(get_db)
):
    venue = Venue(
        name=venue_data.name,
        city=venue_data.city,
        location=json.dumps({"lat": venue_data.location.lat, "lng": venue_data.location.lng}),
        is_active=True
    )
    db.add(venue)
    db.commit()
    db.refresh(venue)
    
    return _venue_to_response(venue)

@router.get("/{venue_id}", response_model=VenueResponse)
async def get_venue(
    venue_id: int,
    db: Session = Depends(get_db)
):
    venue = db.query(Venue).filter(Venue.id == venue_id).first()
    if not venue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Venue not found"
        )
    return _venue_to_response(venue)

@router.get("/{venue_id}/stats", response_model=VenueStats)
async def get_venue_stats(
    venue_id: int,
    db: Session = Depends(get_db)
):
    venue = db.query(Venue).filter(Venue.id == venue_id).first()
    if not venue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Venue not found"
        )
    
    # Total matches
    total_matches = db.query(Match).filter(Match.venue_id == venue_id).count()
    
    # Total unique players
    total_players = db.query(func.count(func.distinct(MatchPlayer.user_id))).join(
        Match, MatchPlayer.match_id == Match.id
    ).filter(Match.venue_id == venue_id).scalar() or 0
    
    # Peak times (by hour)
    matches = db.query(Match).filter(Match.venue_id == venue_id).all()
    hour_counts = {}
    for match in matches:
        hour = match.date_time.hour
        hour_counts[hour] = hour_counts.get(hour, 0) + 1
    
    peak_times = [{"hour": hour, "count": count} for hour, count in sorted(hour_counts.items())]
    
    return VenueStats(
        venue_id=venue.id,
        venue_name=venue.name,
        total_matches=total_matches,
        total_players=total_players,
        peak_times=peak_times
    )

def _venue_to_response(venue: Venue) -> VenueResponse:
    location_data = json.loads(venue.location)
    return VenueResponse(
        id=venue.id,
        name=venue.name,
        city=venue.city,
        location={"lat": location_data["lat"], "lng": location_data["lng"]},
        is_active=venue.is_active
    )

