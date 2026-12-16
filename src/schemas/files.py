from pydantic import BaseModel

from src.constants.suffixes import AUDIO_EXTENSIONS
from src.constants.files import ONE_GB


class UserFileInfoDTO(BaseModel):
    # ↓ файл, который мы будем обрабатывать
    file_path: str
    duration: int  # в минутах
    # Результат распознавания
    transcription_path: str | None = None
    protocol_path: str | None = None
    article_path: str | None = None
    file_id: str | None
    file_name: str


class TgFileInfoDTO(BaseModel):
    is_doc: bool
    file_size: int
    file_id: str
    suffix: str
    file_name: str

    @property
    def is_more_GB(self):
        return self.file_size > ONE_GB

    @property
    def is_audio(self):
        return self.suffix in AUDIO_EXTENSIONS
