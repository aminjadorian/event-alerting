
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from app.core.config import settings
from collections.abc import AsyncIterator

engine = create_async_engine(settings.database_url)
SessionLocal = async_sessionmaker(engine, expires_on_commit=False)

async def get_session() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        yield session