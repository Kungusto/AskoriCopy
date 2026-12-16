from datetime import datetime
from typing import Literal
from pydantic import BaseModel


class PaymentAddDTO(BaseModel):
    user_id: str
    amount: int
    extra_minutes: int | None = None
    status: Literal["pending", "succeeded", "canceled", "waiting_for_capture"] = (
        "pending"
    )
    payed_at: datetime | None = None
    is_applied: bool = False
    tariff_id: int | None = None


class PaymentDTO(PaymentAddDTO):
    payment_id: int


class PaymentPayloadDTO(BaseModel):
    user_id: str
    payment_id: int


class PaymentEditDTO(BaseModel):
    user_id: str | None = None
    amount: int | None = None
    extra_minutes: int | None = None
    status: (
        Literal["pending", "succeeded", "canceled", "waiting_for_capture"] | None
    ) = None
    payed_at: datetime | None = None
    tariff_id: int | None = None
    is_applied: bool | None = False
