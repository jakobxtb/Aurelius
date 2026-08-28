"""Database configuration and session management.

PostgreSQL is optional for local development. The application works fully
with the sample data provider without any database connection.
"""

from __future__ import annotations

import logging
from typing import AsyncGenerator

logger = logging.getLogger(__name__)

# Lazy-loaded engine and session factory
_engine = None
_async_session = None


def _ensure_engine():
    """Lazily create the database engine on first use."""
    global _engine, _async_session
    if _engine is not None:
        return

    from aurelius.config import get_settings
    settings = get_settings()

    db_url = settings.DATABASE_URL
    if "localhost:5432" in db_url:
        logger.info(
            "Using default DATABASE_URL. PostgreSQL may not be running. "
            "Database features will be available when PostgreSQL is started."
        )

    try:
        from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

        _engine = create_async_engine(
            db_url,
            echo=settings.DATABASE_ECHO,
            pool_size=20,
            max_overflow=10,
            pool_pre_ping=True,
        )
        _async_session = async_sessionmaker(
            _engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )
        logger.info("Database engine initialized")
    except Exception as e:
        logger.warning("Failed to initialize database engine: %s", e)
        _engine = None
        _async_session = None


class Base:
    """SQLAlchemy declarative base (placeholder)."""
    pass


def _get_base_class():
    """Get the actual SQLAlchemy DeclarativeBase."""
    try:
        from sqlalchemy.orm import DeclarativeBase
        return DeclarativeBase
    except ImportError:
        return Base


async def get_db() -> AsyncGenerator:
    """Dependency that provides a database session.

    Yields an AsyncSession if PostgreSQL is available.
    """
    _ensure_engine()
    if _async_session is None:
        raise RuntimeError(
            "Database not available. Start PostgreSQL and configure DATABASE_URL."
        )

    async with _async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db() -> None:
    """Create all tables (requires PostgreSQL)."""
    _ensure_engine()
    if _engine is None:
        logger.warning("Database not available, skipping table creation")
        return
    async with _engine.begin() as conn:
        from sqlalchemy.orm import DeclarativeBase
        await conn.run_sync(DeclarativeBase.metadata.create_all)


def is_database_available() -> bool:
    """Check if database engine is initialized."""
    _ensure_engine()
    return _engine is not None
