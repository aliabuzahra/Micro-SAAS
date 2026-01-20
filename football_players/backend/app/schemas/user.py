from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

class UserBase(BaseModel):
    name: str
    email: EmailStr
    city: str

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    avg_rating: float
    matches_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class User(UserResponse):
    pass

