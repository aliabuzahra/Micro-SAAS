from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.v1.dependencies import get_current_user
from app.models.user import User
from app.services.match_service import MatchService
from app.schemas.match import MatchCreate, MatchResponse
from typing import List, Optional

router = APIRouter()

@router.post("", response_model=MatchResponse, status_code=status.HTTP_201_CREATED)
async def create_match(
    match_data: MatchCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new match."""
    service = MatchService(db)
    try:
        match = service.create_match(match_data, current_user.id)
        return service.to_response(match)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get("", response_model=List[MatchResponse])
async def list_matches(
    city: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """List matches, optionally filtered by city."""
    service = MatchService(db)
    matches = service.list_matches(city)
    return [service.to_response(match) for match in matches]

@router.get("/{match_id}", response_model=MatchResponse)
async def get_match(
    match_id: int,
    db: Session = Depends(get_db)
):
    """Get match by ID."""
    service = MatchService(db)
    match = service.get_match_by_id(match_id)
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found"
        )
    return service.to_response(match)

@router.post("/{match_id}/join", response_model=MatchResponse)
async def join_match(
    match_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Join a match."""
    service = MatchService(db)
    try:
        service.join_match(match_id, current_user.id)
        match = service.get_match_by_id(match_id)
        return service.to_response(match)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/{match_id}/complete", response_model=MatchResponse)
async def complete_match(
    match_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Mark match as completed (creator only)."""
    service = MatchService(db)
    try:
        match = service.complete_match(match_id, current_user.id)
        return service.to_response(match)
    except ValueError as e:
        status_code = status.HTTP_403_FORBIDDEN if "creator" in str(e).lower() else status.HTTP_400_BAD_REQUEST
        raise HTTPException(
            status_code=status_code,
            detail=str(e)
        )

