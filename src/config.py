from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

from src.constants.links import (
    YOUTUBE_DOMAINS,
    DZEN_DOMAINS,
    RUTUBE_DOMAINS,
    VKVIDEO_DOMAINS,
)

BASE_DIR: Path = Path(__file__).parent

class Settings(BaseSettings):
    # Режим разработки
    MODE: Literal["LOCAL", "TEST", "DEV", "PROD"]

    # AssemblyAI
    AAI_TOKEN: str
    # ChatGPT
    OPENAI_TOKEN: str
    # Gemini
    GEMINI_TOKEN: str

    # Параметры подключения к БД
    DB_NAME: str
    DB_USER: str
    DB_PASS: str
    DB_HOST: str
    DB_PORT: int

    # URL подключения к БД
    @property
    def DB_URL(self):
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @property
    def SYNC_DB_URL(self):
        return f"postgresql+psycopg2://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    model_config = SettingsConfigDict(env_file=".env")


class PathsConfig:
    DATA_DIR: Path = BASE_DIR / "data"
    METRICS_FILENAME: Path = DATA_DIR / "metrics.csv"
    DOWNLOAD_DIR: Path = BASE_DIR / "downloads"


class LinksConfig:
    YOUTUBE: set[str] = YOUTUBE_DOMAINS
    DZEN: set[str] = DZEN_DOMAINS
    VK_VIDEO: set[str] = VKVIDEO_DOMAINS
    RUTUBE: set[str] = RUTUBE_DOMAINS


class EventsYandexMetricsConfig:
    FREE_TRANSCRIBE_USAGE = "free_transcribe_minutes"
    FREE_TIMECODES_USAGE = "free_transcribe_tokens"
    PURCHASE_SUB = "purchase_transcribe_sub"
    PURCHASE_TOKENS = "purchase_timecode_tokens"
    FIRST_VISIT = "start"


settings = Settings()  # type: ignore
