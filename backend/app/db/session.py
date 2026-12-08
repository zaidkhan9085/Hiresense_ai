"""Database connection (async SQLAlchemy + asyncpg) and the per-request session dependency.

engine        = the connection pool to PostgreSQL (one per app)
AsyncSession  = one "conversation" with the database (one per request), like a pg client
                checked out of a pool in Node
"""

from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import get_settings

settings = get_settings()

# Tests run each request in a fresh event loop; pooled asyncpg connections can't move
# between loops, so tests open a new connection every time (NullPool). Dev/prod use a pool.
if settings.environment == "test":
    engine = create_async_engine(settings.database_url, poolclass=NullPool)
else:
    engine = create_async_engine(settings.database_url, pool_pre_ping=True)

SessionFactory = async_sessionmaker(engine, expire_on_commit=False)


async def get_db_session() -> AsyncIterator[AsyncSession]:
    """FastAPI dependency: open a session for this request, always close it afterwards."""
    async with SessionFactory() as session:  # `async with` = open now, close automatically
        yield session  # the endpoint runs here


DbSession = Annotated[AsyncSession, Depends(get_db_session)]
