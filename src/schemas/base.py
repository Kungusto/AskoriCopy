from pydantic import BaseModel
from typing import Literal


class RecognitionCostsDTO(BaseModel):
    transcription_cost: Literal["basic", "unlimited"] = "basic"
    protocol_cost: Literal["basic", "unlimited"] = "basic"
    timestamps_cost: Literal["basic", "unlimited"] = "basic"
