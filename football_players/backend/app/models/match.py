from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base

class MatchStatus(str, enum.Enum):
    OPEN = "OPEN"
    FULL = "FULL"
    COMPLETED = "COMPLETED"

class Match(Base):
    __tablename__ = "matches"
    
    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False, index=True)
    creator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=True)
    city = Column(String, nullable=False)
    location = Column(String, nullable=False)  # JSON string: {"lat": float, "lng": float}
    date_time = Column(DateTime(timezone=True), nullable=False)
    required_players = Column(Integer, nullable=False)
    status = Column(SQLEnum(MatchStatus), default=MatchStatus.OPEN, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    tenant = relationship("Tenant", back_populates="matches")
    creator = relationship("User", back_populates="created_matches", foreign_keys=[creator_id])
    venue = relationship("Venue", back_populates="matches")
    players = relationship("MatchPlayer", back_populates="match", cascade="all, delete-orphan")
    ratings = relationship("Rating", back_populates="match")

class MatchPlayer(Base):
    __tablename__ = "match_players"
    
    match_id = Column(Integer, ForeignKey("matches.id"), primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    joined_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    match = relationship("Match", back_populates="players")
    user = relationship("User", back_populates="match_participations")

