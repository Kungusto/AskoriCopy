import asyncio
import logging

import aiohttp
from aiohttp import ClientSession


from src.utils.parse import AssemblyAIParser, AsmlyParser
from src.exceptions.integration import (
    AssemblyTimeoutException,
    CannotUploadFileException,
    NoAudioStreamError,
    RecognitionException,
    SrtHasNoAnswerException,
)

log = logging.getLogger(__name__)


class AssemblyAIExceptionFactory:
    _map: dict[str, type[RecognitionException]] = {
        "No audio stream found in the file": NoAudioStreamError,
    }
    base_exception = RecognitionException

    @classmethod
    def from_message(cls, msg: str) -> RecognitionException:
        for pattern, exc in cls._map.items():
            if pattern in msg:
                return exc()
        return cls.base_exception()


class AssemblyAIService:
    """
    Отвечает за транскрибацию/диаризацию/таймкоды, а также парсинг значений
    """

    DEFAULT_TIMEOUT = 1800
    BASE_URL = "https://api.assemblyai.com"

    def __init__(
        self,
        session: ClientSession,
        timeout: int | None = None,
        *, token: str,
    ):
        self.session = session
        self.token = token
        self.audio_url = None
        self.timeout = aiohttp.ClientTimeout(
            total=timeout or self.DEFAULT_TIMEOUT,
            connect=30,
        )

    async def start_diarization(self, temp_path: str) -> str:
        """Принимает на вход расположение временного файла с видео, возвращает текстовую диаризацию"""
        # Step 1: upload file in AssemblyAI
        await self._upload_file(temp_path=temp_path)
        # Step 2: create and wait end of transcription
        transcript_request = self.diarize_json

        transcript_id = await self.create_transcript(
            transcript_request=transcript_request
        )
        logging.info("[ ] Диаризация аудио началась (transcript_id=%s)", transcript_id)
        return transcript_id

    def _handle_diarization(self, model_response: dict) -> str | None:
        match model_response:
            case {"status": "failed", "error": warning_msg}:
                # Текст предупреждения
                logging.warning("[!] Непредвиденное поведение: %s", warning_msg)
                raise self._get_aai_exc(msg=warning_msg)
            case {"status": "error", "error": error_msg}:
                # Текст ошибки
                logging.error("[!] Непредвиденное поведение: %s", error_msg)
                raise self._get_aai_exc(msg=error_msg)
            case {"status": "OK", "result": segments}:
                grouped_segments = AssemblyAIParser.parse_speakers(segments=segments)
                result_text = AsmlyParser().format_segments(segments=grouped_segments)
                logging.info("[X] Обработка файла успешно завершена")
                return result_text
        return None

    async def get_aai_srt(self, temp_path: str):
        """
        Принимает на вход путь к файлу с видео/аудио

        Возвращает субтитры в формате srt, пример:
        668
        00:29:30,240 --> 00:29:34,259
        Текст для обработки
        """
        logging.info("[ ] Начинаю обработку файла для таймкодов")
        await self._upload_file(temp_path=temp_path)
        transcript_id = await self.create_transcript(
            transcript_request=self.transcript_json
        )
        aai_answer = await self._wait_aai_answer(transcript_id=transcript_id)
        match aai_answer:
            # Нужно убедиться, что транскрибация прошла успешно, а затем получить srt
            case {"status": "OK", "result": _}:
                srt_resposne = await self._get_srt_by_transcript(
                    transcript_id=transcript_id
                )
                match srt_resposne:
                    case {"status": "OK", "text": srt_text}:
                        return srt_text
                    case _:
                        raise SrtHasNoAnswerException
            case {"status": "failed"} | {"status": "error"}:
                self.handle_not_ok_answer(response=aai_answer)

    async def create_transcript(self, transcript_request: dict) -> str:
        """
        Принимает на вход параметры для запроса, начинает обработку на стороне API,
        а затем возращает её ID
        """
        headers = self.json_headers
        try:
            response = await self.session.post(
                f"{self.BASE_URL}/v2/transcript",
                json=transcript_request,
                headers=headers,
                timeout=self.timeout,
            )
        except asyncio.TimeoutError as ex:
            log.warning("Тайм-аут Error")
            raise AssemblyTimeoutException from ex

        response_json = await response.json()
        response.raise_for_status()
        if not response_json.get("id"):
            raise RecognitionException()
        return response_json["id"]

    def handle_not_ok_answer(self, response: dict):
        match response:
            case {"status": "failed", "error": warning_msg}:
                # Текст предупреждения
                logging.warning(f"[!] Непредвиденное поведение: {warning_msg}")
                raise self._get_aai_exc(msg=warning_msg)
            case {"status": "error", "error": error_msg}:
                # Текст ошибки
                logging.error(f"[!] Непредвиденная ошибка: {error_msg}")
                raise self._get_aai_exc(msg=error_msg)

    @staticmethod
    def _get_aai_exc(msg: str):
        return AssemblyAIExceptionFactory.from_message(msg=msg)

    async def _wait_aai_answer(self, transcript_id: int) -> dict:
        """Дожидается завершения обработки по принципу polling"""
        headers = self.base_headers
        while True:
            try:
                status_response = await self.session.get(
                    url=f"{self.BASE_URL}/v2/transcript/{transcript_id}",
                    headers=headers,
                    timeout=self.timeout,
                )
            except asyncio.TimeoutError as ex:
                log.info("Тайм-аут Error")
                raise AssemblyTimeoutException from ex
            data = await status_response.json()
            if data["status"] == "completed":
                return {"status": "OK", "result": data.get("utterances")}
            elif data["status"] in ("error", "failed"):
                exc_msg = data["error"]
                return {
                    "status": data["status"],
                    "error": exc_msg,
                }
            await asyncio.sleep(1)

    async def _get_srt_by_transcript(self, transcript_id: int):
        """Принимает на вход ID генерации, возращает ее srt (если обработка завершена)"""
        try:
            response = await self.session.get(
                url=f"{self.BASE_URL}/v2/transcript/{transcript_id}/srt",
                headers=self.binary_headers,
                timeout=self.timeout,
            )
        except asyncio.TimeoutError as ex:
            log.info("Тайм-аут Error")
            raise AssemblyTimeoutException from ex
        srt_text = await response.text()
        return {"status": "OK", "text": srt_text}

    async def _upload_file(self, temp_path: str) -> str:
        """Загружает файл в хранилище aai, сохраняет путь к аудио в атрибутах"""
        headers = self.binary_headers
        try:
            with open(temp_path, "rb") as stream:
                response = await self.session.post(
                    f"{self.BASE_URL}/v2/upload", headers=headers,
                    data=stream, timeout=self.timeout,
                )
        except asyncio.TimeoutError as ex:
            log.info("Тайм-аут Error")
            raise AssemblyTimeoutException from ex

        response_json = await response.json()
        if response.status >= 300:
            logging.error(
                "[!] Непредвиденное поведение во время загрузки файла, "
                "текст ошибки: %s",
                response_json.get("error"),
            )
            raise CannotUploadFileException
        audio_url = response_json.get("upload_url")
        # set audio_path attribute
        if not audio_url:
            raise CannotUploadFileException()
        self.audio_url = audio_url
        return audio_url

    @property
    def binary_headers(self):
        """Для отправки raw/audio/video данных"""
        return {
            "Authorization": self.token,
            "content-type": "application/octet-stream",
        }

    @property
    def json_headers(self):
        """Для запросов с JSON"""
        return {
            "Authorization": self.token,
            "content-type": "application/json",
        }

    @property
    def base_headers(self):
        """Только авторизация, без указания content-type"""
        return {
            "Authorization": self.token,
        }

    @property
    def diarize_json(self):
        if self.audio_url is None:
            raise ValueError("Attribute audio_url is necessary")
        return {
            "audio_url": self.audio_url,
            "speaker_labels": True,  # если нужна диаризация
            "language_code": "ru",
            "speech_models": ["universal-2"],
            "format_text": True,
        }

    @property
    def transcript_json(self):
        if self.audio_url is None:
            raise ValueError("Attribute audio_url is necessary")
        return {
            "audio_url": self.audio_url,
            "language_code": "ru",
            "speech_models": ["universal-2"],
            "format_text": True,
        }
