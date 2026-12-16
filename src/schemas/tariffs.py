from typing import Literal
from pydantic import BaseModel

type ResourceType = Literal["minutes", "tokens"]


class TariffAddDTO(BaseModel):
    title: str
    price: int
    type: Literal["sub", "one_time"]
    duration: int
    tokens: int | None = None
    minutes: int | None = None
    resource_type: ResourceType
    price_per_minute: float | None = None
    emoji: str = "🔹"
    brackets_text: str = ""


class TariffDTO(TariffAddDTO):
    tariff_id: int


class TariffEditDTO(BaseModel):
    title: str | None = None
    tokens: int | None = None
    price: int | None = None
    type: Literal["sub", "one_time"] | None = None
    duration: int | None = None
    price_per_minute: float | None = None
