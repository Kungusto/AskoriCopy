import typing
import aio_pika
from aio_pika.pool import Pool
from contextlib import asynccontextmanager

from src.config import settings

if typing.TYPE_CHECKING:
    pass


async def get_pool() -> Pool:
    return await Pool(
        constructor=aio_pika.connect_robust(url=settings.RMQ_URL), max_size=3
    )


@asynccontextmanager
async def get_connection():
    pool = await get_pool()
    async with pool.acquire() as conn:
        yield conn
