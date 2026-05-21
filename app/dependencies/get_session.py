"""Database session dependency for FastAPI routes.

Provides async database session management for request handlers.
"""

from typing import AsyncGenerator
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.db import engine


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Provide a database session for the duration of a request.
    
    Creates an async database session that is automatically closed
    after the request completes. Use as a FastAPI dependency.
    
    Yields:
        AsyncSession: An active database session.
        
    Example:
        >>> @app.get("/users")
        >>> async def get_users(session: AsyncSession = Depends(get_session)):
        >>>     # Use session to query database
        >>>     pass
    """
    async_session = async_sessionmaker(
        engine, expire_on_commit=False, class_=AsyncSession
    )

    async with async_session() as session:
        yield session
