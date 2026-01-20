from sqlalchemy import Column, Integer, String, DateTime, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    city = Column(String, nullable=False)
    avg_rating = Column(Float, default=0.0)
    matches_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    created_matches = relationship("Match", back_populates="creator", foreign_keys="Match.creator_id")
    match_participations = relationship("MatchPlayer", back_populates="user", cascade="all, delete-orphan")
    ratings_given = relationship("Rating", back_populates="from_user", foreign_keys="Rating.from_user_id")
    ratings_received = relationship("Rating", back_populates="to_user", foreign_keys="Rating.to_user_id")

