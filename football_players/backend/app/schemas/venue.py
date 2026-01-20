from pydantic import BaseModel
from typing import Optional, List
from app.schemas.match import Location

class VenueBase(BaseModel):
    name: str
    city: str
    location: Location

class VenueCreate(VenueBase):
    pass

class VenueResponse(BaseModel):
    id: int
    name: str
    city: str
    location: Location
    is_active: bool
    
    class Config:
        from_attributes = True

class Venue(VenueResponse):
    pass

class VenueStats(BaseModel):
    venue_id: int
    venue_name: str
    total_matches: int
    total_players: int
    peak_times: List[dict]  # [{"hour": int, "count": int}]

