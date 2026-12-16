from pathlib import Path
from secrets import compare_digest
from typing import Literal
from uuid import UUID, uuid4

import anyio
from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile
from fastapi.security import APIKeyHeader
from pydantic import BaseModel

from src.services.jobs import Result

key_header = APIKeyHeader(name="X-Taskori-Key", auto_error=False)


async def authorize(request: Request, key: str | None = Depends(key_header)):
    if not key or not compare_digest(key.encode(), request.app.state.key.encode()):
        raise HTTPException(401, "Требуется ключ доступа")


router = APIRouter(prefix="/api/v1/jobs", dependencies=[Depends(authorize)])
LIMIT = 100 * 1024 * 1024


class Job(BaseModel):
    id: UUID
    status: Literal["pending", "processing", "completed", "failed"]
    error: str | None = None


@router.post("", status_code=202)
async def upload(request: Request, file: UploadFile) -> Job:
    jobs = request.app.state.jobs
    if not jobs.token:
        raise HTTPException(503, "Не настроен AssemblyAI")
    if Path(file.filename or "").suffix.lower() not in {".mp3", ".wav", ".m4a", ".mp4"}:
        raise HTTPException(415, "Ожидается MP3, WAV, M4A или MP4")
    if not file.size:
        raise HTTPException(400, "Пустой файл")
    if file.size > LIMIT:
        raise HTTPException(413, "Максимум 100 МиБ")
    job_id = str(uuid4())
    path = jobs.directory / job_id
    try:
        async with await anyio.open_file(path, "xb") as target:
            while chunk := await file.read(1024 * 1024):
                await target.write(chunk)
        jobs.enqueue(job_id)
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    return Job(id=job_id, status="pending")


def lookup(request: Request, job_id: UUID):
    row = request.app.state.jobs.get(str(job_id))
    if row is None:
        raise HTTPException(404, "Задача не найдена")
    return row


@router.get("/{job_id}")
async def status(request: Request, job_id: UUID) -> Job:
    return Job(**dict(lookup(request, job_id)))


@router.get("/{job_id}/result")
async def result(request: Request, job_id: UUID) -> Result:
    row = lookup(request, job_id)
    if row["status"] != "completed":
        raise HTTPException(409, row["error"] or "Обработка не завершена")
    return Result.model_validate_json(row["result"])
