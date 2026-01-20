"""
Tenant model for multi-tenancy support.
"""
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import secrets
from app.core.database import Base


class Tenant(Base):
    """
    Tenant model for multi-tenant architecture.
    
    Each tenant represents a separate organization/customer using the platform.
    All data is isolated by tenant_id.
    """
    __tablename__ = "tenants"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False, index=True)
    api_key = Column(String, unique=True, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    users = relationship("User", back_populates="tenant", cascade="all, delete-orphan")
    matches = relationship("Match", back_populates="tenant", cascade="all, delete-orphan")
    ratings = relationship("Rating", back_populates="tenant", cascade="all, delete-orphan")
    venues = relationship("Venue", back_populates="tenant", cascade="all, delete-orphan")
    
    @staticmethod
    def generate_api_key() -> str:
        """
        Generate a secure API key for the tenant.
        
        Returns:
            Secure random API key string
        """
        return secrets.token_urlsafe(32)
