from typing import Literal
from pydantic import BaseModel


class UsageCheckDTO(BaseModel):
    is_allowed: bool
    cost: int
    resource_type: Literal["minutes", "tokens"]
