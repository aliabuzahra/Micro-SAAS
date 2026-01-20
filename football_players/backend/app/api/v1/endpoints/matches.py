from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from app.core.database import get_db
from app.api.v1.dependencies import get_current_user
from app.models.user import User
from app.models.match import Match, MatchPlayer, MatchStatus
from app.models.venue import Venue
from app.schemas.match import MatchCreate, MatchResponse, MatchJoin
import json
from typing import List, Optional

router = APIRouter()

@router.post("", response_model=MatchResponse, status_code=status.HTTP_201_CREATED)
async def create_match(
    match_data: MatchCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Validate venue if provided
    if match_data.venue_id:
        venue = db.query(Venue).filter(Venue.id == match_data.venue_id).first()
        if not venue:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Venue not found"
            )
    
    # Create match
    match = Match(
        creator_id=current_user.id,
        venue_id=match_data.venue_id,
        city=match_data.city,
        location=json.dumps({"lat": match_data.location.lat, "lng": match_data.location.lng}),
        date_time=match_data.date_time,
        required_players=match_data.required_players,
        status=MatchStatus.OPEN
    )
    db.add(match)
    db.commit()
    db.refresh(match)
    
    # Add creator as first player
    match_player = MatchPlayer(match_id=match.id, user_id=current_user.id)
    db.add(match_player)
    db.commit()
    
    return _match_to_response(match, db)

@router.get("", response_model=List[MatchResponse])
async def list_matches(
    city: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Match)
    
    if city:
        query = query.filter(Match.city.ilike(f"%{city}%"))
    
    matches = query.order_by(Match.date_time.asc()).all()
    return [_match_to_response(match, db) for match in matches]

@router.get("/{match_id}", response_model=MatchResponse)
async def get_match(
    match_id: int,
    db: Session = Depends(get_db)
):
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found"
        )
    return _match_to_response(match, db)

@router.post("/{match_id}/join", response_model=MatchResponse)
async def join_match(
    match_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found"
        )
    
    if match.status != MatchStatus.OPEN:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Match is not open for joining"
        )
    
    # Check if already joined
    existing = db.query(MatchPlayer).filter(
        and_(MatchPlayer.match_id == match_id, MatchPlayer.user_id == current_user.id)
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already joined this match"
        )
    
    # Check if match is full
    current_count = db.query(MatchPlayer).filter(MatchPlayer.match_id == match_id).count()
    if current_count >= match.required_players:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Match is already full"
        )
    
    # Join match
    match_player = MatchPlayer(match_id=match_id, user_id=current_user.id)
    db.add(match_player)
    
    # Update match status if full
    new_count = current_count + 1
    if new_count >= match.required_players:
        match.status = MatchStatus.FULL
    
    db.commit()
    db.refresh(match)
    
    return _match_to_response(match, db)

@router.post("/{match_id}/complete", response_model=MatchResponse)
async def complete_match(
    match_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found"
        )
    
    # Only creator can complete
    if match.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only match creator can complete the match"
        )
    
    if match.status == MatchStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Match is already completed"
        )
    
    match.status = MatchStatus.COMPLETED
    db.commit()
    db.refresh(match)
    
    return _match_to_response(match, db)

def _match_to_response(match: Match, db: Session) -> MatchResponse:
    # Get creator
    creator = db.query(User).filter(User.id == match.creator_id).first()
    
    # Get venue if exists
    venue = None
    venue_name = None
    if match.venue_id:
        venue = db.query(Venue).filter(Venue.id == match.venue_id).first()
        venue_name = venue.name if venue else None
    
    # Get players
    match_players = db.query(MatchPlayer).filter(MatchPlayer.match_id == match.id).all()
    players = []
    for mp in match_players:
        user = db.query(User).filter(User.id == mp.user_id).first()
        players.append({
            "user_id": user.id,
            "name": user.name,
            "joined_at": mp.joined_at
        })
    
    # Parse location
    location_data = json.loads(match.location)
    
    return MatchResponse(
        id=match.id,
        creator_id=match.creator_id,
        creator_name=creator.name,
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

