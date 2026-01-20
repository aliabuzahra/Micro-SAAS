from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.venue_service import VenueService
from app.schemas.venue import VenueCreate, VenueResponse, VenueStats

router = APIRouter()

@router.post("", response_model=VenueResponse, status_code=status.HTTP_201_CREATED)
async def create_venue(
    venue_data: VenueCreate,
    db: Session = Depends(get_db)
):
    """Create a new venue."""
    service = VenueService(db)
    venue = service.create_venue(venue_data)
    return service.to_response(venue)

@router.get("/{venue_id}", response_model=VenueResponse)
async def get_venue(
    venue_id: int,
    db: Session = Depends(get_db)
):
    """Get venue by ID."""
    service = VenueService(db)
    venue = service.get_venue_by_id(venue_id)
    if not venue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Venue not found"
        )
    return service.to_response(venue)

@router.get("/{venue_id}/stats", response_model=VenueStats)
async def get_venue_stats(
    venue_id: int,
    db: Session = Depends(get_db)
):
    """Get venue statistics."""
    service = VenueService(db)
    try:
        return service.get_venue_stats(venue_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )

