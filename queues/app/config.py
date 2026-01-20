from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional
import os


class Settings(BaseSettings):
    # Database
    database_url: str = Field(
        default="postgresql://postgres:postgres@localhost:5432/queue_saas",
        env="DATABASE_URL",
        description="PostgreSQL database connection URL"
    )
    
    # Redis
    redis_url: str = Field(
        default="redis://localhost:6379/0",
        env="REDIS_URL",
        description="Redis connection URL"
    )
    
    # JWT - SECRET_KEY is required in production
    secret_key: str = Field(
        default="your-secret-key-change-in-production",
        env="SECRET_KEY",
        description="Secret key for JWT token signing. MUST be changed in production!"
    )
    algorithm: str = Field(
        default="HS256",
        env="ALGORITHM",
        description="JWT algorithm"
    )
    access_token_expire_minutes: int = Field(
        default=30,
        env="ACCESS_TOKEN_EXPIRE_MINUTES",
        description="JWT token expiration time in minutes"
    )
    
    # Application
    app_name: str = Field(
        default="Queue SaaS",
        env="APP_NAME",
        description="Application name"
    )
    debug: bool = Field(
        default=False,
        env="DEBUG",
        description="Debug mode (should be False in production)"
    )
    
    # Workers configuration
    workers: int = Field(
        default=4,
        env="WORKERS",
        description="Number of Uvicorn workers"
    )
    
    # Stripe configuration
    stripe_secret_key: Optional[str] = Field(
        default=None,
        env="STRIPE_SECRET_KEY",
        description="Stripe secret key (required for payments)"
    )
    stripe_public_key: Optional[str] = Field(
        default=None,
        env="STRIPE_PUBLIC_KEY",
        description="Stripe public key (required for payments)"
    )
    stripe_webhook_secret: Optional[str] = Field(
        default=None,
        env="STRIPE_WEBHOOK_SECRET",
        description="Stripe webhook secret for verifying webhook events"
    )
    stripe_api_version: str = Field(
        default="2023-10-16",
        env="STRIPE_API_VERSION",
        description="Stripe API version"
    )
    frontend_url: str = Field(
        default="http://localhost:3000",
        env="FRONTEND_URL",
        description="Frontend URL for redirects after payment"
    )
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        # Validate on initialization
        validate_assignment = True
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Warn if using default secret key in production
        if self.secret_key == "your-secret-key-change-in-production" and not self.debug:
            import warnings
            warnings.warn(
                "SECRET_KEY is using default value! This is insecure for production. "
                "Please set SECRET_KEY environment variable.",
                UserWarning
            )


settings = Settings()

