from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import create_access_token, verify_otp
from app.schemas.auth import RegisterRequest, LoginRequest, Token
from app.services.user_service import UserService
from app.models.tenant import Tenant
from datetime import timedelta
from app.core.config import settings

router = APIRouter()

def get_or_create_default_tenant(db: Session) -> Tenant:
    """
    Get or create the default tenant for the platform.
    """
    tenant = db.query(Tenant).filter(Tenant.name == settings.DEFAULT_TENANT_NAME).first()
    if tenant:
        return tenant

    tenant = Tenant(
        name=settings.DEFAULT_TENANT_NAME,
        api_key=Tenant.generate_api_key()
    )
    db.add(tenant)
    db.commit()
    db.refresh(tenant)
    return tenant

@router.post("/register", response_model=Token)
async def register(
    request: RegisterRequest,
    db: Session = Depends(get_db)
):
    """Register a new user."""
    # Verify OTP (stub - to be implemented)
    if not verify_otp(request.otp):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid OTP"
        )
    
    # Use service layer
    user_service = UserService(db)
    tenant = get_or_create_default_tenant(db)
    try:
        user = user_service.create_user(request, tenant.id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "email": user.email,
            "tenant_id": tenant.id
        },
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/login", response_model=Token)
async def login(
    request: LoginRequest,
    db: Session = Depends(get_db)
):
    """Login user."""
    # Verify OTP (stub - to be implemented)
    if not verify_otp(request.otp):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid OTP"
        )
    
    # Use service layer
    user_service = UserService(db)
    tenant = get_or_create_default_tenant(db)
    user = user_service.verify_user_credentials(request.email, request.password, tenant.id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "email": user.email,
            "tenant_id": tenant.id
        },
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

