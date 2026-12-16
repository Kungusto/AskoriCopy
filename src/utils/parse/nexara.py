from io import BytesIO
import logging
from pathlib import Path
from typing import Literal

import requests
from src.config import settings
from src.utils.parse import ParseHelper

import aiohttp


class NexaraAPIError(Exception):
    """Исключение-обёртка для ошибок Nexara API."""

    def __init__(self, status: int, detail: str | None = None):
        self.status = status
        self.detail = detail or f"Nexara API returned status {status}"
        super().__init__(self.detail)


class NexaraService:
    BASE_URL = "https://api.nexara.ru/api/v1/audio/transcriptions"
    ALLOWED_TASKS = ["transcribe", "diarize"]
    ALLOWED_DIARIZATION_SETTINGS = ["general", "meeting", "telephonic"]

    def __init__(self, session: aiohttp.ClientSession):
        self.session = session

    async def recognize_audio(
        self,
        audio_file: bytes | Path,
        task: Literal["transcribe", "diarize"] = "transcribe",
        diarization_setting: Literal["general", "meeting", "telephonic"] = "meeting",
        timestamp_granularities: Literal["segment", "word"] = "segment",
        response_format: list[
            Literal["json", "text", "srt", "verbose_json", "vtt"]
        ] = "json",
    ) -> str:
        if task not in self.ALLOWED_TASKS:
            raise ValueError(
                "Not supported task type\n"
                f"Supported types: {', '.join(self.ALLOWED_TASKS)}"
            )
        if diarization_setting not in self.ALLOWED_DIARIZATION_SETTINGS:
            raise ValueError(
                "Not supported diarization_settings\n"
                f"Supported diarization_settings: {', '.join(self.ALLOWED_DIARIZATION_SETTINGS)}"
            )

        api_key = settings.NEXARA_TOKEN

        headers = {
            "Authorization": f"Bearer {api_key}",
        }

        filename = "to_recognize.mp3"
        mime_type = "audio/mp3"

        # Создаём FormData
        form = aiohttp.FormData()

        if isinstance(audio_file, Path):
            file_stream = open(audio_file, "rb")
        else:
            file_stream = BytesIO(audio_file)
            # Убедимся, что указатель на начало
            try:
                file_stream.seek(0)
            except Exception:
                pass
        form.add_field(
            name="file",
            value=file_stream,  # поток с байтами файла
            filename=filename,  # имя файла
            content_type=mime_type,  # MIME-тип
        )
        # Остальные поля формы
        form.add_field("response_format", response_format)
        form.add_field("task", task)
        form.add_field("diarization_setting", diarization_setting)
        form.add_field("timestamp_granularities[]", timestamp_granularities)
        # На случай если будет передано None

        logging.info("Жду ответа от Nexara")
        response = await self.session.post(
            url=self.BASE_URL, data=form, headers=headers
        )
        logging.info("Ответ от Nexara получен! status=%s", response.status)
        # Получаем тело ответа
        response = await response.json()
        return ParseHelper().nexara.parse_nexara_json(
            response=response, task=task, response_format=response_format
        )

    def recognize_audio_sync(self, audio_file: bytes) -> str:
        api_key = settings.NEXARA_TOKEN

        headers = {
            "Authorization": f"Bearer {api_key}",
        }

        filename = "to_recognize.mp3"
        mime_type = "audio/mp3"

        # Создаём FormData
        files = {
            "file": (filename, BytesIO(audio_file), mime_type),
        }
        data = {
            "response_format": "json",
            "task": "diarize",
            "diarization_setting": "meeting",
        }

        logging.info("Жду ответа от Nexara")
        response = requests.post(
            url=self.BASE_URL, files=files, data=data, headers=headers
        )
        logging.info("Ответ от Nexara получен! status=%s", response.status_code)

        raw_text = None
        try:
            raw_text = response.text
        except Exception:
            raw_text = None

        transcription = None
        try:
            transcription = response.json()
        except Exception:
            logging.debug("Nexara sync response is not valid JSON, raw: %s", raw_text)

        logging.debug("Nexara raw sync response: %s", transcription or raw_text)

        return None
