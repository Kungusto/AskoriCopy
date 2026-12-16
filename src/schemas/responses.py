from pydantic import BaseModel


class ParsedAudioMessageDTO(BaseModel):
    user_id: str
    file_path: str | None
    duration: int
    user_balance: int
    edit_message_id: int
    file_id: str


class BgFileHandlerAnswerDTO(BaseModel):
    file_path: str
    user_id: str
    file_id: str | None
    edit_message_id: int
    duration: int
    file_name: str
