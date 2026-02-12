"""Database setup and session management for LibreWatch."""

from contextlib import contextmanager
from typing import Generator

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import get_settings
from app.models import Base

# Create engine
_settings = get_settings()

# Use StaticPool for in-memory SQLite to share database across connections
_is_memory_db = _settings.database_url == "sqlite:///:memory:"

engine: Engine = create_engine(
    _settings.database_url,
    connect_args={"check_same_thread": False},  # Needed for SQLite
    poolclass=StaticPool if _is_memory_db else None,
)

# Session factory
SessionLocal: sessionmaker[Session] = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def init_db() -> None:
    """Create all database tables. Call on application startup."""
    Base.metadata.create_all(bind=engine)


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency that yields a database session.
    Automatically closes session after request completes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def get_db_context() -> Generator[Session, None, None]:
    """Context manager for database sessions outside of FastAPI requests."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
