from datetime import datetime
from pydantic import BaseModel


class EventDTO(BaseModel):
    event_id: int
    user_id: str
    event_type: str
    event_time: datetime


class EventAddDTO(BaseModel):
    user_id: str
    event_type: str
    event_time: datetime


class EventEditDTO(BaseModel):
    user_id: str | None = None
    event_type: str | None = None
    event_time: datetime | None = None
