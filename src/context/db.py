from contextlib import asynccontextmanager
from src.utils.dbmanager import DBManager
from src.database import async_session_maker


def get_manager():
    return DBManager(session_factory=async_session_maker)


@asynccontextmanager
async def get_db():
    async with get_manager() as db:
        yield db
