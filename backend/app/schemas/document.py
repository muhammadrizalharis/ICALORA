import unicodedata
from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints


def _printable(value: str) -> str:
    if any(unicodedata.category(c) in {"Cc", "Cf", "Cs", "Zl", "Zp"} for c in value):
        raise ValueError("memuat karakter yang tidak terlihat")
    return value


Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120), AfterValidator(_printable)]


class FolderIn(BaseModel):
    name: Title


class FolderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class DocumentUpdate(BaseModel):
    title: Title
    folder_id: int | None = None


class DocumentIn(DocumentUpdate):
    body: str = Field(max_length=600_000)


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    folder_id: int | None
    words: int
    bytes: int
    created_at: datetime


class DocumentDetail(DocumentOut):
    body: str
    reports: int
