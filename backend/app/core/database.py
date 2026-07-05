"""
Async SQLAlchemy engine + session factory. Uses SQLite for local/hackathon
dev (zero setup); swap DATABASE_URL to Postgres (Cloud SQL) for production
without touching any other code.
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

engine = create_async_engine(settings.database_url, echo=False, future=True)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


class Base(DeclarativeBase):
    pass


async def get_db():
    """FastAPI dependency: yields a DB session per-request."""
    async with AsyncSessionLocal() as session:
        yield session


async def init_db():
    """Create tables on startup. For production, use Alembic migrations instead."""
    async with engine.begin() as conn:
        from app import models_db  # noqa: F401 ensures models are registered
        await conn.run_sync(Base.metadata.create_all)
