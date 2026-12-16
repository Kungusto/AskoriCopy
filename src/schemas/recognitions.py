from datetime import datetime
from typing import Literal
from pydantic import BaseModel


class RecognitionAddDTO(BaseModel):
    user_id: str
    duration: int
    recognition_type: Literal["transcripton_and_protocol", "timestamps"]
    created_at: datetime


class RecognitionDTO(BaseModel):
    recognition_id: int


class RecognitionEditDTO(BaseModel):
    user_id: str | None = None
    duration: int | None = None
    recognition_type: str | None = None
    created_at: datetime | None = None


class RecognitionInfoDTO(BaseModel):
    user_id: str
    type: Literal["transcripton_and_protocol", "timestamps"]


class LastRecognitionTypeDTO(BaseModel):
    type: Literal["transcripton_and_protocol", "timestamps"]
