from src.exceptions.base import TaskoriException, TaskoriHTTPException


class ObjectNotFoundException(TaskoriException):
    detail = "Объект не найден"


class ForeignKeyException(TaskoriException):
    detail = "Внешний ключ не найден"


class AlreadyExistsException(TaskoriException):
    detail = "Этот объект уже существует"


class ObjectNotFoundHTTPException(TaskoriHTTPException):
    detail = "Объект не найден"
    status_code = 404
