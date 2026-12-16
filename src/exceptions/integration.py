from src.exceptions.base import TaskoriException


class IntegrationBaseException(TaskoriException):
    detail = "Что-то пошло не так во время обработки. Попробуйте еще раз"
    send_alert = True


class CannotUploadFileException(IntegrationBaseException):
    detail = "Ошибка при загрузке файла с модель"


class RecognitionException(IntegrationBaseException):
    detail = "Ошибка при распознавании аудио"


class NoAudioStreamError(RecognitionException):
    detail = "В файле нет аудиодорожки или он повреждён"


class SrtHasNoAnswerException(IntegrationBaseException):
    detail = "Ошибка при получении таймкодов"


class GeminiReturnEmptyMessageException(IntegrationBaseException):
    detail = "Модель не отвечает, попробуйте еще раз"


class AssemblyTimeoutException(IntegrationBaseException):
    detail = "Обработка заняла слишком много времени. Попробуйте повторить запрос"


class EmptyResponseException(IntegrationBaseException):
    detail = "Модель вернула пустой ответ"
    send_alert = False
