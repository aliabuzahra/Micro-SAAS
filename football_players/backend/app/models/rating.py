from sqlalchemy import Column, Integer, ForeignKey, DateTime, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class Rating(Base):
    __tablename__ = "ratings"
    
    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False, index=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    from_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    to_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    stars = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        CheckConstraint('stars >= 1 AND stars <= 5', name='stars_range'),
    )
    
    # Relationships
    tenant = relationship("Tenant", back_populates="ratings")
    match = relationship("Match", back_populates="ratings")
    from_user = relationship("User", back_populates="ratings_given", foreign_keys=[from_user_id])
    to_user = relationship("User", back_populates="ratings_received", foreign_keys=[to_user_id])

