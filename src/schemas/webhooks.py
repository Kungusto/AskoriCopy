from typing import Literal
from pydantic import BaseModel

from src.schemas.payments import PaymentPayloadDTO


class YookassaNotificationDTO(BaseModel):
    type: str
    event: str
    object: dict


class PaymentObjectDTO(BaseModel):
    metadata: PaymentPayloadDTO
    status: Literal["pending", "waiting_for_capture", "succeeded", "canceled"]
