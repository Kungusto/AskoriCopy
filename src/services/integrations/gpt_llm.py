from io import BytesIO


from openai import AsyncOpenAI

from src.config import settings
from src.constants.gemini import GEMINI_BASE_URL
from src.decorators.retries import RetryDecoService
from src.exceptions.integration import EmptyResponseException


class OpenAIService:
    def __init__(
        self,
    ):
        self.client = None

    async def _request(
        self,
        messages: int,
        temperature: int,
        max_completion_tokens: int,
        model: str,
        response_format: dict | None = None,
    ) -> str:
        if self.client is None:
            raise ValueError("Клиент класса не найден")
        response = await self.client.chat.completions.create(
            model=model,
            messages=messages,
            response_format=response_format,
            temperature=temperature,
            max_completion_tokens=max_completion_tokens,
        )
        if response is None:
            raise EmptyResponseException
        return response.choices[0].message.content

    async def send_message(
        self,
        messages: list[dict[str, str]],
        temperature: int = 1,
        max_completion_tokens: int = 5000,
        model: str = "gpt-3.5-turbo",
        response_format: dict | None = None,
    ):
        """
        Шаблон messages:
        {"role": "system", "content": "Ты - полезный ассистент."},
        {"role": "user", "content": Привет, как дела?},
        """
        text = await self._request(
            messages=messages,
            response_format=response_format,
            temperature=temperature,
            max_completion_tokens=max_completion_tokens,
            model=model,
        )
        return text

    async def upload_file(self, file_bytes: bytes) -> str:
        file = await self.client.files.create(
            file=("transcription.txt", BytesIO(file_bytes), "application/pdf"),
            purpose="user_data",
        )
        return file.id


class GeminiOpenAIService(OpenAIService):
    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=settings.GEMINI_TOKEN,
            base_url=GEMINI_BASE_URL,
        )

    @RetryDecoService.retry_models(first_model="gemini-2.5-pro")
    async def send_message(
        self,
        messages: list[dict[str, str]],
        temperature: int = 1,
        max_completion_tokens: int = 5000,
        response_format: dict | None = None,
        model: str = "gemini-2.5-pro",
    ):
        return await super().send_message(
            messages=messages,
            temperature=temperature,
            max_completion_tokens=max_completion_tokens,
            model=model,
            response_format=response_format,
        )


class GPTOpenAIService(OpenAIService):
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_TOKEN)

    @RetryDecoService.retry_models(first_model="gpt-4o-mini")
    async def send_message(
        self,
        messages: list[dict[str, str]],
        temperature: int = 1,
        max_completion_tokens: int = 5000,
        response_format: dict | None = None,
        model: str = "gpt-4o-mini",
    ):
        return await super().send_message(
            messages=messages,
            temperature=temperature,
            max_completion_tokens=max_completion_tokens,
            model=model,
            response_format=response_format,
        )
