from src.exceptions.base import TaskoriHTTPException


class JsonDecodeHTTPException(TaskoriHTTPException):
    detail = "Невалидный запрос"
    status_code = 422
