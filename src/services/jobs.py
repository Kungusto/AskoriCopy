import asyncio
import logging
import sqlite3
from pathlib import Path

import aiohttp
from pydantic import BaseModel

from src.services.integrations.asmly import AssemblyAIService


class Segment(BaseModel):
    speaker: str
    start: int
    end: int
    text: str


class Result(BaseModel):
    text: str
    segments: list[Segment]


class Jobs:
    """Single process, single consumer. Never replay an ambiguous paid POST."""

    def __init__(self, directory: Path, token: str):
        self.directory = directory
        self.token = token
        self.ready = asyncio.Event()
        self.db = sqlite3.connect(directory / "jobs.sqlite3", isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.execute("""CREATE TABLE IF NOT EXISTS jobs (
            id TEXT PRIMARY KEY, status TEXT, remote TEXT, result TEXT, error TEXT)""")
        self.db.execute("""UPDATE jobs SET status='failed', error='Отправка прервана'
            WHERE status='processing' AND remote IS NULL""")
        for row in self.db.execute("SELECT id FROM jobs WHERE status != 'pending'"):
            (directory / row["id"]).unlink(missing_ok=True)

    def enqueue(self, job_id):
        self.db.execute("INSERT INTO jobs(id,status) VALUES (?, 'pending')", (job_id,))
        self.ready.set()

    def get(self, job_id):
        return self.db.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()

    async def run(self, session):
        while self.token:
            row = self.db.execute("""SELECT * FROM jobs WHERE status IN ('processing','pending')
                ORDER BY rowid LIMIT 1""").fetchone()
            if row is None:
                self.ready.clear()
                await self.ready.wait()
                continue
            uid = row["id"]
            self.db.execute("UPDATE jobs SET status='processing' WHERE id=?", (uid,))
            service = AssemblyAIService(session, token=self.token)
            path = self.directory / uid
            try:
                async with asyncio.timeout(1800):
                    remote = row["remote"]
                    if not remote:
                        remote = await service.start_diarization(str(path))
                        self.db.execute("UPDATE jobs SET remote=? WHERE id=?", (remote, uid))
                        path.unlink(missing_ok=True)
                    data = await poll(service, remote)
                    result = Result(text=data.get("text") or "", segments=data.get("utterances") or [])
                self.db.execute("UPDATE jobs SET status='completed',result=? WHERE id=?",
                                (result.model_dump_json(), uid))
            except Exception as exc:
                logging.error("Job %s failed: %s", uid, type(exc).__name__)
                self.db.execute("UPDATE jobs SET status='failed',error=? WHERE id=?",
                                ("Не удалось распознать запись", uid))
            finally:
                path.unlink(missing_ok=True)


async def poll(service, remote):
    failures = 0
    while True:
        try:
            async with service.session.get(
                f"{service.BASE_URL}/v2/transcript/{remote}",
                headers=service.base_headers, timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                response.raise_for_status()
                data = await response.json()
        except (aiohttp.ClientError, TimeoutError):
            failures += 1
            if failures >= 3:
                raise
        else:
            failures = 0
            if data["status"] == "completed":
                return data
            if data["status"] not in ("queued", "processing"):
                raise ValueError("Transcription failed")
        await asyncio.sleep(3)
