from pydantic import BaseModel


class IsCachedMixin(BaseModel):
    is_cached: bool
