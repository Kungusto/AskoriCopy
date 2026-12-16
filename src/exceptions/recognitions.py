from src.exceptions.base import TaskoriException, TaskoriHTTPException


class RecognitionNotFoundExceptoin(TaskoriException):
    detail = "Сессия распознавания не найдена"


class RecognitionNotFoundHTTPException(TaskoriHTTPException):
    detail = "Сессия распознавания не найдена"
    status_code = 404
