from fastapi import HTTPException


class TaskoriException(Exception):
    detail = "Непредвиденная ошибка"
    send_alert: bool = False

    def __init__(self, *args, **kwargs):
        super().__init__(self.detail, *args, **kwargs)


class TaskoriHTTPException(HTTPException):
    detail = "Произошла непредвиденная ошибка"
    status_code = 400

    def __init__(self):
        super().__init__(detail=self.detail, status_code=self.status_code)
