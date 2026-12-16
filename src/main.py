import asyncio
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from secrets import token_urlsafe

import aiohttp
from fastapi import FastAPI
from pydantic_settings import BaseSettings, SettingsConfigDict

from src.api.core import router
from src.services.jobs import Jobs


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    aai_token: str = ""
    taskori_key: str = ""
    taskori_data: Path = Path("data/api")


def create_app(settings: Settings | None = None):
    config = settings or Settings()

    @asynccontextmanager
    async def lifespan(app):
        directory = config.taskori_data
        directory.mkdir(parents=True, exist_ok=True)
        key_file = directory / "access.key"
        if not config.taskori_key and not key_file.exists():
            key_file.write_text(token_urlsafe(32), encoding="ascii")
        app.state.key = config.taskori_key or key_file.read_text(encoding="ascii").strip()
        jobs = Jobs(directory, config.aai_token.strip())
        app.state.jobs = jobs
        async with aiohttp.ClientSession() as session:
            task = asyncio.create_task(jobs.run(session))
            try:
                yield
            finally:
                task.cancel()
                with suppress(asyncio.CancelledError):
                    await task
                jobs.db.close()

    app = FastAPI(title="Taskori", version="1.0", lifespan=lifespan)
    app.include_router(router)

    @app.get("/health")
    async def health():
        return {"status": "ok", "configured": bool(config.aai_token.strip())}

    return app


app = create_app()
