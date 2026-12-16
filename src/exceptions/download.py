from src.constants.download import SUPPORTED_SERVICES
from src.exceptions.base import TaskoriException


class UnprotectedProtocolException(TaskoriException):
    detail = (
        "Система не поддерживает незащищенный протокол http://..., "
        "используйте https://..."
    )


class DownloadFailedException(TaskoriException):
    default_detail = (
        "Не удалось скачать видео. "
        "Попробуйте повторить позже или отправьте уже скачанный файл."
    )


class UnsupportedMediaTypeException(TaskoriException):
    detail = (
        "Данный сервис не поддерживается. "
        f"Список поддерживаемых сервисов: {', '.join(SUPPORTED_SERVICES)}"
    )
