from functools import wraps
from src.constants.llm import LLM_MODELS
import logging
from openai import RateLimitError
import re
import asyncio


class RetryDecoService:
    @classmethod
    def retry_models(
        cls,
        first_model: str,
        llm_models: list[str] = LLM_MODELS,
    ):
        llm_models = cls._set_first(
            models_list=llm_models,
            target_el=first_model,
        )

        def wrapper(func):
            @wraps(func)
            async def inner(self, *args, **kwargs):
                for model in llm_models:
                    try:
                        self.model = model
                        logging.info("Запрос на модель %r", model)
                        return await func(self, *args, **kwargs)
                    except RateLimitError as ex:
                        msg = ex.response.json()["error"]["message"]
                        sleep_seconds = cls._parse_sleep(msg=msg)
                        logging.warning("Наткнулся на лимит TPM, message: %s", msg)
                        logging.warning("sleep(%s) до обновления лимита", sleep_seconds)
                        await asyncio.sleep(sleep_seconds)
                    except Exception as ex:
                        logging.error("Ошибка при вызове LLM: %s", ex)
                        raise

            return inner

        return wrapper

    @classmethod
    def _parse_sleep(cls, msg: str) -> int:
        ms_match = re.search(r"(\d+)ms", msg)
        if ms_match:
            ms = int(ms_match.group(1))
        else:
            ms = 5000
        return ms / 1000

    @classmethod
    def _set_first(cls, models_list: list[str], target_el: str) -> list[str]:
        try:
            target_idx = models_list.index(target_el)
            del models_list[target_idx]
            return [target_el] + models_list[0:]
        except ValueError:
            raise ValueError("Элемент не найден")
