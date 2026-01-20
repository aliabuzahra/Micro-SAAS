from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool
from app.config import settings

# Connection pool configuration for autoscaling
# pool_size: number of connections to maintain
# max_overflow: additional connections beyond pool_size
# pool_pre_ping: verify connections before using
engine = create_engine(
    settings.database_url,
    poolclass=QueuePool,
    pool_size=20,  # Base pool size
    max_overflow=40,  # Additional connections under load
    pool_pre_ping=True,  # Verify connections
    pool_recycle=3600,  # Recycle connections after 1 hour
    echo=False
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

