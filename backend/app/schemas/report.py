from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from ..models import Kind, Status

MAX_OTHERS = 10


class SingleIn(BaseModel):
    document_id: int


class CitationsIn(SingleIn):
    style: Literal["auto", "apa", "number"] = "auto"


class CompareIn(SingleIn):
    others: list[int] = Field(min_length=1, max_length=MAX_OTHERS)
    min_words: int = Field(default=8, ge=5, le=20)
    skip_quotes: bool = True
    skip_references: bool = True


class ReportOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    kind: Kind
    title: str
    status: Status
    error: str
    score: str
    created_at: datetime
    finished_at: datetime | None


class Used(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str


class ReportDetail(ReportOut):
    options: dict
    documents: list[Used]
    result: dict | None


class Piece(BaseModel):
    text: str
    match: int | None
    skipped: bool


class PairDetail(BaseModel):
    left: list[Piece]
    right: list[Piece]
