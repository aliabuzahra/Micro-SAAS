from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from app.models.match import MatchStatus

class Location(BaseModel):
    lat: float
    lng: float

class MatchBase(BaseModel):
    city: str
    location: Location
    date_time: datetime
    required_players: int = Field(gt=1, description="Must be at least 2 players")
    venue_id: Optional[int] = None

class MatchCreate(MatchBase):
    pass

class MatchPlayerInfo(BaseModel):
    user_id: int
    name: str
    joined_at: datetime
    
    class Config:
        from_attributes = True

class MatchResponse(BaseModel):
    id: int
    creator_id: int
    creator_name: str
    venue_id: Optional[int]
    venue_name: Optional[str]
    city: str
    location: Location
    date_time: datetime
    required_players: int
    status: MatchStatus
    current_players: int
    players: List[MatchPlayerInfo]
    created_at: datetime
    
    class Config:
        from_attributes = True

class Match(MatchResponse):
    pass

class MatchJoin(BaseModel):
    pass

