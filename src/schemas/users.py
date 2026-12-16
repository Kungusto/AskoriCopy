from datetime import date, datetime
from pydantic import BaseModel, field_validator

from src.schemas.user_subs import UserSubWithRelsDTO


class UserAddDTO(BaseModel):
    user_id: str
    client_id: str | None = None
    username: str | None
    tokens_balance: int = 0
    minutes_balance: int = 0
    referral_link_id: int | None = None
    is_got_start_bonus: bool
    is_got_sub_bonus: bool
    user_sub_id: int | None = None


class UserDTO(UserAddDTO):
    registration_date: datetime
    last_activity: datetime
    tokens_balance: int
    is_banned: bool
    is_admin: bool
    is_blocked: bool
    free_handlings: int


class UserWithRelsDTO(UserDTO):
    current_sub: UserSubWithRelsDTO | None


class UserEditDTO(BaseModel):
    last_activity: datetime | None = None
    tokens_balance: int | None = None
    minutes_balance: int | None = None
    is_banned: bool | None = None
    is_admin: bool | None = None
    is_blocked: bool | None = None
    username: str | None = None
    referral_code: str | None = None
    referraled_by: str | None = None
    free_handlings: int | None = None
    is_got_start_bonus: bool | None = None
    is_got_sub_bonus: bool | None = None
    user_sub_id: int | None = None


class UserIdDTO(BaseModel):
    user_id: str


class AnalyticsUserDTO(BaseModel):
    # Данные пользователя
    user_id: str
    tokens_balance: int
    referral_link_id: int | None = None
    is_blocked: bool
    username: str | None
    registration_date: date
    is_blocked: bool
    tokens_balance: int
    minutes_balance: int
    # Данные по тарифам

    # Данные по генерациям
    ## Токены
    first_tokens_handling_date: date | None
    last_tokens_handling_date: date | None
    first_tokens_purchase: date | None
    first_purchase_amount: int | None
    days_between_first_handling_and_first_purchase: int | None = 0
    last_purchased_token_package: str | None = None
    total_token_packages_purchased: int | None = 0
    total_tokens_purchased: int | None = 0
    total_token_payments_amount: int | None = 0

    ## Транскрибация
    first_transcription_date: date | None
    last_transcription_date: date | None
    first_transcription_tariff_purchase_date: date | None
    first_purchased_transcription_tariff: str | None
    first_transcription_purchase_amount: int | None
    days_between_first_transcription_and_first_purchase: int | None
    current_transcription_tariff: str | None
    total_transcription_payments_amount: int

    timestamps_handled_minutes: int
    transcripton_and_protocol_handled_minutes: int
    comment: str | None = None

    @field_validator(
        "transcripton_and_protocol_handled_minutes",
        "timestamps_handled_minutes",
        mode="before",
    )
    def serialize_minutes(cls, val: int | None) -> int:
        if val is None:
            return 0
        return val

    @field_validator(
        "first_transcription_date",
        "last_transcription_date",
        "first_transcription_tariff_purchase_date",
        mode="before",
    )
    @classmethod
    def remove_timezone(cls, value):
        if isinstance(value, datetime) and value.tzinfo is not None:
            return value.replace(tzinfo=None)
        return value


class MessageDTO(BaseModel):
    """Задаем текст для каждого пользователя (блок уведомлений)"""

    user_id: int
    text: str
    buttons_key: str | None = None  # Ключ в словаре BUTTONS_FOR_SCHEDULED_MESSAGE
    image_filename: str | None = None
