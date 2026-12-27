from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from .account import UserOut


class PolicyData(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    max_documents: int = Field(ge=1, le=1000)
    max_document_kb: int = Field(ge=1, le=500)
    max_reports: int = Field(ge=1, le=1000)
    max_waiting: int = Field(ge=1, le=50)


class UserRow(UserOut):
    documents: int
    kilobytes: int
    reports: int


class AuditOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    at: datetime
    actor: str
    action: str
    detail: str
