from src.services.integrations.gpt_llm import (
    GPTOpenAIService,
    GeminiOpenAIService,
)


class BaseLLMService:
    """Сервис для быстрого обращения к LLM"""

    def __init__(
        self,
    ):
        self.gpt = GPTOpenAIService()
        self.gemini = GeminiOpenAIService()


llm_service = BaseLLMService()
