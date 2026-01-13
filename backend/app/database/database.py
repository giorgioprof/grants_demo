import ssl
import time
from typing import Any

from sqlalchemy.engine import Result
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.sql import Executable
from sqlmodel import create_engine
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.settings import settings

DATABASE_URL = (
    f"postgresql+asyncpg://{settings.DATABASE_USER}:{settings.DATABASE_PASSWORD}@"
    f"{settings.DATABASE_HOST}/{settings.DATABASE_DB}?ssl=prefer"
)
ssl_context = ssl.create_default_context()
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE

engine = create_async_engine(
    DATABASE_URL,
    future=True,
    echo=settings.DEBUG,
    pool_size=10, 
    max_overflow=20,
    pool_timeout=30,  
    pool_recycle=3600,
    pool_pre_ping=True,
)

SYNC_DATABASE_URL = (
    f"postgresql+psycopg2://{settings.DATABASE_USER}:{settings.DATABASE_PASSWORD}@"
    f"{settings.DATABASE_HOST}/{settings.DATABASE_DB}?sslmode=prefer"
)

# NEW: Sync engine for APScheduler
sync_engine = create_engine(
    SYNC_DATABASE_URL,
    pool_size=5,  # Smaller pool for scheduler
    max_overflow=10,
    pool_timeout=30,
    pool_recycle=3600,
    pool_pre_ping=True,
)


async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)
