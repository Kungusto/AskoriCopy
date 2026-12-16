import time
from pydantic import BaseModel, Field


class EventDTO(BaseModel):
    ClientID: str
    Target: str
    DateTime: int = Field(default_factory=lambda: int(time.time()))

    def csv_row(self) -> list[str]:
        return [self.ClientID, self.Target, str(self.DateTime)]
