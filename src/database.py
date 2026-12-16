from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool
from src.config import settings

engine = create_async_engine(url=settings.DB_URL)
engine_null_pool = create_async_engine(url=settings.DB_URL, poolclass=NullPool)

async_session_maker = async_sessionmaker(bind=engine, expire_on_commit=False)
async_session_maker_null_pool = async_sessionmaker(
    bind=engine_null_pool, expire_on_commit=False
)

sync_engine = create_engine(url=settings.SYNC_DB_URL)

sync_session_maker = sessionmaker(bind=sync_engine)


class Base(DeclarativeBase):
    pass
