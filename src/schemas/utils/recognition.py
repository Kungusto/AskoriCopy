from pathlib import Path
from src.schemas.mixins.recognitions import IsCachedMixin


class GettingStringResultSchema(IsCachedMixin):
    result: str


class GettingPathSchema(IsCachedMixin):
    result: Path
