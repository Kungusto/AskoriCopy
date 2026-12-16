import time
from abc import ABC

from pydantic import BaseModel, Field


class Aliasable(ABC, BaseModel):
    @classmethod
    def alias_keys(cls) -> list[str]:
        return [field.alias for field in cls.model_fields.values()]


class MetricsDTO(Aliasable):
    client_id: str = Field(alias="ClientID")
    target: str = Field(alias="Target")
    datetime: int = Field(default_factory=lambda: int(time.time()), alias="DateTime")

    model_config = {"ser_dict_by_alias": True}
