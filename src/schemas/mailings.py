from pydantic import BaseModel
from typing import Literal, Union


class IntervalDTO(BaseModel):
    hours: int
    minutes: int
    seconds: int

    @property
    def is_valid(self):
        if self.minutes >= 60 or self.minutes < 0:
            return False
        if self.seconds >= 60 or self.seconds < 0:
            return False
        return self.hours or self.minutes or self.seconds

    def __repr__(self):
        return f"Часов: {self.hours}; минут: {self.minutes}; секунд: {self.seconds}"

    def exclude_zero(self) -> dict:
        result = {}
        if self.hours != 0:
            result["hour"] = self.hours
        if self.minutes != 0:
            result["minute"] = self.minutes
        if self.seconds != 0:
            result["second"] = self.seconds
        return result

    def exclude_zero_reschedule(self) -> dict:
        result = {}
        if self.hours != 0:
            result["hours"] = self.hours
        if self.minutes != 0:
            result["minutes"] = self.minutes
        if self.seconds != 0:
            result["seconds"] = self.seconds
        return result


class DateDTO(BaseModel):
    hour: int
    minute: int
    second: int

    @property
    def is_valid(self):
        if self.hour >= 24 or self.hour < 0:
            return False
        if self.minute >= 60 or self.minute < 0:
            return False
        if self.second >= 60 or self.second < 0:
            return False
        return self.hour or self.minute or self.second

    def __repr__(self):
        return f"Часов: {self.hour}; минут: {self.minute}; секунд: {self.second}"


class MailingTaskDTO(BaseModel):
    job_id: str  # то, что будет хранить шедулер
    job_name: str | None = None  # удобочитаемое имя таски
    schedule: Union[IntervalDTO, DateDTO] | None = None
    text: str | None = None
    users_type: Literal["active", "unactive", "all", "custom"] | None = None
    # Сколько должен юзер пользоваться/не пользоваться ботом,
    # чтобы получить эту рассылку
    extra_data: dict = {}  # Храним количество дней/список ID
    image_filename: str | None = None
