from datetime import datetime
from pydantic import BaseModel

from src.schemas.tariffs import TariffDTO


class UserSubAddDTO(BaseModel):
    user_id: str
    payment_id: int
    expires_in: datetime
    tariff_id: int
    expiration_notified: bool = False


class UserSubDTO(UserSubAddDTO):
    user_sub_id: int


class UserSubWithRelsDTO(UserSubDTO):
    tariff: TariffDTO | None = None


class UserSubEditDTO(BaseModel):
    user_id: str | None = None
    payment_id: int | None = None
    expires_in: datetime | None = None
    tariff_id: int | None = None
