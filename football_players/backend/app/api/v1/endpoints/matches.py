from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.v1.dependencies import get_current_user, get_current_tenant
from app.models.user import User
from app.models.tenant import Tenant
from app.services.match_service import MatchService
from app.schemas.match import MatchCreate, MatchResponse
from typing import List, Optional

router = APIRouter()

@router.post("", response_model=MatchResponse, status_code=status.HTTP_201_CREATED)
async def create_match(
    match_data: MatchCreate,
    current_user: User = Depends(get_current_user),
    current_tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Create a new match."""
    service = MatchService(db)
    try:
        match = service.create_match(match_data, current_user.id, current_tenant.id)
        return service.to_response(match, current_tenant.id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND if "not found" in str(e).lower() else status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get("", response_model=List[MatchResponse])
async def list_matches(
    city: Optional[str] = Query(None),
    current_tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """List matches, optionally filtered by city."""
    service = MatchService(db)
    matches = service.list_matches(current_tenant.id, city)
    return [service.to_response(match, current_tenant.id) for match in matches]

@router.get("/{match_id}", response_model=MatchResponse)
async def get_match(
    match_id: int,
    current_tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Get match by ID."""
    service = MatchService(db)
    match = service.get_match_by_id(match_id, current_tenant.id)
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found"
        )
    return service.to_response(match, current_tenant.id)

@router.post("/{match_id}/join", response_model=MatchResponse)
async def join_match(
    match_id: int,
    current_user: User = Depends(get_current_user),
    current_tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Join a match."""
    service = MatchService(db)
    try:
        service.join_match(match_id, current_user.id, current_tenant.id)
        match = service.get_match_by_id(match_id, current_tenant.id)
        return service.to_response(match, current_tenant.id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND if "not found" in str(e).lower() else status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/{match_id}/complete", response_model=MatchResponse)
async def complete_match(
    match_id: int,
    current_user: User = Depends(get_current_user),
    current_tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Mark match as completed (creator only)."""
    service = MatchService(db)
    try:
        match = service.complete_match(match_id, current_user.id, current_tenant.id)
        return service.to_response(match, current_tenant.id)
    except ValueError as e:
        message = str(e).lower()
        if "not found" in message:
            status_code = status.HTTP_404_NOT_FOUND
        elif "creator" in message:
            status_code = status.HTTP_403_FORBIDDEN
        else:
            status_code = status.HTTP_400_BAD_REQUEST
        raise HTTPException(
            status_code=status_code,
            detail=str(e)
        )

