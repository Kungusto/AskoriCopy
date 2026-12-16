from fastapi import Depends
from typing import Annotated
from aiogram import Bot

from src.context.db import get_db
from src.utils.dbmanager import DBManager
from src.config import settings
from src.connectors.s3manager import get_s3_manager
from src.utils.S3manager import S3Manager


async def get_db_session():
    async with get_db() as db:
        yield db


DBDep = Annotated[DBManager, Depends(get_db_session)]


async def bot_session():
    bot = Bot(settings.TG_TOKEN)
    try:
        yield bot
    finally:
        await bot.session.close()


BotDep = Annotated[Bot, Depends(bot_session)]


async def get_s3_session():
    s3_manager = get_s3_manager()
    async with s3_manager.client() as s3:
        yield s3


S3Dep = Annotated[S3Manager, Depends(get_s3_session)]
