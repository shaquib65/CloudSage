"""Database schema bootstrap for CloudSage services.

This module provides automatic table creation on service startup.
It ensures all required tables exist before services begin processing.

Behavior:
- When docker compose up is run against a fresh Postgres volume:
  - Each service calls init_db_schema() during its startup.
  - By the time init_db_schema() runs, the service has already imported its own
    models (via routers, dependencies, etc.), so those models are already
    registered in Base.metadata.
  - init_db_schema() will:
    - connect to the shared Postgres DB
    - create all tables that are registered in Base.metadata (only missing ones)
  - Subsequent calls from other services will see the tables already exist and 
    complete quickly without errors.

The function is idempotent: running it multiple times is safe (SQLAlchemy 
create_all already behaves this way).

IMPORTANT: This module does NOT import service-specific models. It relies on
the fact that models are already imported by the service before init_db_schema()
is called. This prevents "Table X is already defined" errors.
"""

from shared.db.base import Base
from shared.db.session import get_async_engine
from shared.utils.logging import get_logger

logger = get_logger("db-bootstrap")


async def init_db_schema() -> None:
    """
    Initialize database schema by creating all required tables.

    This function:
    - Creates all tables defined in Base.metadata (which are already registered
      by the time this function is called, since the service has imported its models)
    - Is idempotent (safe to call multiple times)
    - Only creates tables that don't already exist

    Note: This function does NOT import models. It assumes models are already
    imported and registered in Base.metadata by the calling service.

    Raises:
        Exception: If database connection or table creation fails
    """
    logger.info("Initializing database schema...")

    # Get the async engine
    engine = get_async_engine()

    # Create all tables that are registered in Base.metadata
    # This is idempotent - it only creates missing tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    logger.info("DB bootstrap: ensured all tables for this service exist")

