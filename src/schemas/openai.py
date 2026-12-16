from typing import List
from pydantic import BaseModel, Field


class TimestampEntry(BaseModel):
    """Модель для одной записи таймкода в results."""

    start_time: str = Field(..., max_length=8)
    topic: str = Field(..., max_length=100)
    end_time: str | None = Field(None, max_length=8)


class TimestampsResponse(BaseModel):
    """Основная модель ответа для timestamps чанка."""

    comment: str = Field(
        default="",
        max_length=50,
        description="Короткий actionable комментарий от prev (или '')",
    )
    results: List[TimestampEntry] = Field(
        default_factory=list,
        description="Кумулятивный список таймкодов, отсортированный по start_time",
    )
    summary: str = Field(
        ..., max_length=150, description="Кумулятивный обзор видео (<150 слов)"
    )
    chunk: str = Field(..., description="Входной SRT-чанк для chain (вернуть как есть)")
    chunk_result: List[TimestampEntry] = Field(
        default_factory=list,
        description="Локальный список таймкодов только из текущего chunk (не мерженные, для дебага)",
    )
    error: str | None = None  # Не в Field, для опциональной ошибки
