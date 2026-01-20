from pydantic import BaseModel
from datetime import datetime

class RatingBase(BaseModel):
    match_id: int
    to_user_id: int
    stars: int

class RatingCreate(RatingBase):
    pass

class RatingResponse(BaseModel):
    id: int
    match_id: int
    from_user_id: int
    from_user_name: str
    to_user_id: int
    to_user_name: str
    stars: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class Rating(RatingResponse):
    pass

