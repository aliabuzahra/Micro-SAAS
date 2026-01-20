#!/usr/bin/env python3
"""
Script to apply database migrations
"""
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from alembic.config import Config
from alembic import command
from app.config import settings
from app.logging_config import setup_logging, get_logger

# Setup logging
setup_logging()
logger = get_logger(__name__)


def apply_migrations():
    """Apply all pending migrations"""
    try:
        logger.info("Starting migration process...")
        logger.info(f"Database URL: {settings.database_url.split('@')[-1] if '@' in settings.database_url else 'configured'}")
        
        # Get alembic config
        alembic_cfg = Config("alembic.ini")
        
        # Override database URL
        alembic_cfg.set_main_option("sqlalchemy.url", settings.database_url)
        
        # Check current revision
        logger.info("Checking current database revision...")
        try:
            command.current(alembic_cfg)
        except Exception as e:
            logger.warning(f"Could not get current revision: {e}")
            logger.info("This might be a fresh database. Proceeding with migration...")
        
        # Apply migrations
        logger.info("Applying migrations...")
        command.upgrade(alembic_cfg, "head")
        
        logger.info("✅ Migrations applied successfully!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error applying migrations: {str(e)}", exc_info=True)
        return False


if __name__ == "__main__":
    success = apply_migrations()
    sys.exit(0 if success else 1)
