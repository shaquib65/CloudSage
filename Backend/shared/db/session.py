"""Database session management for CloudSage services."""

from typing import AsyncGenerator, Generator

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import Session, sessionmaker

from .config import get_database_url


# Global session factories and engines
_sync_session_factory: sessionmaker[Session] | None = None
_async_session_factory: async_sessionmaker[AsyncSession] | None = None
_async_engine = None


def _get_sync_engine():
    """Create or return a sync SQLAlchemy engine."""
    database_url = get_database_url()
    # Ensure we're using psycopg driver
    if database_url.startswith("postgresql://"):
        database_url = database_url.replace("postgresql://", "postgresql+psycopg://", 1)
    elif not database_url.startswith("postgresql+psycopg://"):
        raise ValueError(
            f"Unsupported database URL format. Expected postgresql+psycopg://, got: {database_url[:20]}..."
        )
    return create_engine(database_url, echo=False, pool_pre_ping=True)


def _get_async_engine():
    """Create or return an async SQLAlchemy engine."""
    global _async_engine
    if _async_engine is None:
        database_url = get_database_url()
        # Convert to async URL format
        if database_url.startswith("postgresql+psycopg://"):
            database_url = database_url.replace("postgresql+psycopg://", "postgresql+psycopg://", 1)
        elif database_url.startswith("postgresql://"):
            database_url = database_url.replace("postgresql://", "postgresql+psycopg://", 1)
        else:
            raise ValueError(
                f"Unsupported database URL format. Expected postgresql+psycopg://, got: {database_url[:20]}..."
            )
        _async_engine = create_async_engine(
            database_url,
            echo=False,
            pool_pre_ping=True,
            future=True,
        )
    return _async_engine


def get_async_engine():
    """
    Get the shared async SQLAlchemy engine.

    Returns:
        AsyncEngine instance
    """
    return _get_async_engine()


def get_session() -> Generator[Session, None, None]:
    """
    Get a synchronous database session.

    Yields:
        SQLAlchemy Session instance

    Example:
        ```python
        for session in get_session():
            # Use session
            user = session.query(User).first()
            break  # Session is closed after context exits
        ```
    """
    global _sync_session_factory

    if _sync_session_factory is None:
        engine = _get_sync_engine()
        _sync_session_factory = sessionmaker(
            bind=engine,
            autocommit=False,
            autoflush=False,
            expire_on_commit=False,
        )

    session = _sync_session_factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Get an asynchronous database session.

    Yields:
        SQLAlchemy AsyncSession instance

    Example:
        ```python
        async for session in get_async_session():
            # Use session
            result = await session.execute(select(User))
            user = result.scalar_one_or_none()
            break  # Session is closed after context exits
        ```
    """
    global _async_session_factory

    if _async_session_factory is None:
        engine = get_async_engine()
        _async_session_factory = async_sessionmaker(
            bind=engine,
            class_=AsyncSession,
            autocommit=False,
            autoflush=False,
            expire_on_commit=False,
        )

    async with _async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise

