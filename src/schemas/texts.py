from pydantic import BaseModel


class TextDTO(BaseModel):
    text_id: int
    title: str  # Человекочитаемое название
    text_key: str  # Название внутри логики бота
    text: str  # Сам текст ответа


class TextAddDTO(BaseModel):
    title: str
    text_key: str
    text: str


class TextTitleAndKeyDTO(BaseModel):
    text_id: int
    text_key: str
    title: str


class TextEditDTO(BaseModel):
    title: str | None = None
    text_key: str | None = None
    text: str | None = None
