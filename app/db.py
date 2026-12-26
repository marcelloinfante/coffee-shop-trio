"""Database engine configuration for SQLAlchemy.

This module creates and exports the async database engine used
throughout the application for database connections.
"""

from sqlalchemy.ext.asyncio import create_async_engine

from app.config import settings

engine = create_async_engine(settings.database_url)
