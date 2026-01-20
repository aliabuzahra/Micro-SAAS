#!/usr/bin/env python3
"""
Script to check migration status
"""
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from alembic.config import Config
from alembic import command
from alembic.script import ScriptDirectory
from app.config import settings
from app.logging_config import setup_logging, get_logger

# Setup logging
setup_logging()
logger = get_logger(__name__)


def check_migrations():
    """Check migration status"""
    try:
        logger.info("Checking migration status...")
        logger.info(f"Database URL: {settings.database_url.split('@')[-1] if '@' in settings.database_url else 'configured'}")
        
        # Get alembic config
        alembic_cfg = Config("alembic.ini")
        alembic_cfg.set_main_option("sqlalchemy.url", settings.database_url)
        
        # Get script directory
        script = ScriptDirectory.from_config(alembic_cfg)
        
        # Get current revision
        try:
            current_rev = command.current(alembic_cfg)
            logger.info(f"Current database revision: {current_rev}")
        except Exception as e:
            logger.warning(f"Could not get current revision: {e}")
            logger.info("Database might not have any migrations applied yet.")
            current_rev = None
        
        # Get head revision
        head_rev = script.get_current_head()
        logger.info(f"Head revision: {head_rev}")
        
        # Check if migrations are up to date
        if current_rev == head_rev:
            logger.info("✅ Database is up to date!")
            return True
        else:
            logger.warning("⚠️  Database is not up to date. Run migrations to update.")
            return False
        
    except Exception as e:
        logger.error(f"❌ Error checking migrations: {str(e)}", exc_info=True)
        return False


if __name__ == "__main__":
    success = check_migrations()
    sys.exit(0 if success else 1)
