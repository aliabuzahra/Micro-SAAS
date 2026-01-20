"""
User service for user-related business logic.
"""
from sqlalchemy.orm import Session
from typing import Optional
from app.models.user import User
from app.schemas.auth import RegisterRequest
from app.core.security import get_password_hash, verify_password


class UserService:
    """Service for user-related business logic."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_user(self, user_data: RegisterRequest, tenant_id: int) -> User:
        """
        Create a new user.
        
        Args:
            user_data: User registration data
            tenant_id: Tenant ID (CRITICAL: from authenticated context)
        
        Returns:
            Created User object
        
        Raises:
            ValueError: If email already exists for this tenant
        """
        # Check if user exists (within tenant)
        existing_user = self.db.query(User).filter(
            User.email == user_data.email,
            User.tenant_id == tenant_id  # CRITICAL: Filter by tenant
        ).first()
        
        if existing_user:
            raise ValueError("Email already registered")
        
        # Create user
        hashed_password = get_password_hash(user_data.password)
        user = User(
            tenant_id=tenant_id,  # CRITICAL: Set tenant_id
            name=user_data.name,
            email=user_data.email,
            city=user_data.city,
            password_hash=hashed_password
        )
        
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        
        return user
    
    def get_user_by_email(self, email: str, tenant_id: int) -> Optional[User]:
        """
        Get user by email (within tenant).
        
        Args:
            email: User email address
            tenant_id: Tenant ID (CRITICAL: from authenticated context)
        
        Returns:
            User object if found, None otherwise
        """
        return self.db.query(User).filter(
            User.email == email,
            User.tenant_id == tenant_id  # CRITICAL: Filter by tenant
        ).first()
    
    def get_user_by_id(self, user_id: int, tenant_id: int) -> Optional[User]:
        """
        Get user by ID (within tenant).
        
        Args:
            user_id: User ID
            tenant_id: Tenant ID (CRITICAL: from authenticated context)
        
        Returns:
            User object if found, None otherwise
        """
        return self.db.query(User).filter(
            User.id == user_id,
            User.tenant_id == tenant_id  # CRITICAL: Filter by tenant
        ).first()
    
    def verify_user_credentials(self, email: str, password: str, tenant_id: int) -> Optional[User]:
        """
        Verify user credentials (within tenant).
        
        Args:
            email: User email
            password: Plain text password
            tenant_id: Tenant ID (CRITICAL: from authenticated context)
        
        Returns:
            User object if credentials are valid, None otherwise
        """
        user = self.get_user_by_email(email, tenant_id)
        if not user:
            return None
        
        if not hasattr(user, 'password_hash') or not verify_password(password, user.password_hash):
            return None
        
        return user
