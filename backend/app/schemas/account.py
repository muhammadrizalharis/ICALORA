from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from ..models import Role

Username = Annotated[str, StringConstraints(to_lower=True, pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]{2,31}$")]
Name = Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^[^\W\d_][\w .,'-]{1,59}$")]
Password = Annotated[str, StringConstraints(min_length=10, max_length=128)]


class Credentials(BaseModel):
    username: Username
    password: str = Field(max_length=128)


class Registration(BaseModel):
    username: Username
    name: Name
    password: Password


class PasswordChange(BaseModel):
    old: str = Field(max_length=128)
    new: Password


class Closing(BaseModel):
    password: str = Field(max_length=128)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    name: str
    role: Role
    active: bool
    created_at: datetime


class UserUpdate(BaseModel):
    role: Role
    active: bool
