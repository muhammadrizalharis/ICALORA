"""Ketergantungan bersama: basis data dan pengguna yang sedang masuk."""
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from ..models import Role, User
from ..services.accounts import session_user

COOKIE = "icalora_session"


def get_db(request: Request) -> Iterator[Session]:
    with request.app.state.sessions.begin() as db:
        yield db


# scope="function": perubahan disimpan sebelum jawaban dikirim, jadi permintaan berikutnya melihatnya.
Db = Annotated[Session, Depends(get_db, scope="function")]


def current_user(request: Request, db: Db) -> User:
    user = session_user(db, request.cookies.get(COOKIE, ""))
    if user is None:
        raise HTTPException(401, "Silakan masuk dulu.")
    return user


CurrentUser = Annotated[User, Depends(current_user)]


def admin_user(user: CurrentUser) -> User:
    if user.role != Role.ADMIN:
        raise HTTPException(403, "Halaman ini khusus admin.")
    return user


AdminUser = Annotated[User, Depends(admin_user)]
