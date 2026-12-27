"""Daftar, masuk, keluar, dan ganti kata sandi."""
from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import JSONResponse

from ..models import User, record
from ..schemas.account import Closing, Credentials, PasswordChange, Registration, UserOut
from ..services import accounts
from .deps import COOKIE, CurrentUser, Db

router = APIRouter(prefix="/api/auth", tags=["akun"])


def _client(request: Request) -> str:
    return request.client.host if request.client else "?"


def _start_session(request: Request, response: Response, db: Db, user: User) -> None:
    settings = request.app.state.settings
    response.set_cookie(
        COOKIE, accounts.open_session(db, user, settings.session_hours), max_age=settings.session_hours * 3600,
        httponly=True, samesite="strict", secure=settings.cookie_secure,
    )


@router.get("/config")
def config(request: Request) -> dict:
    return {"allow_registration": request.app.state.settings.allow_registration}


@router.post("/register", response_model=UserOut, status_code=201)
def register(data: Registration, request: Request, response: Response, db: Db):
    if not request.app.state.settings.allow_registration:
        raise HTTPException(403, "Pendaftaran ditutup. Hubungi admin.")
    limiter = request.app.state.register_limiter
    if limiter.blocked(_client(request)):
        raise HTTPException(429, "Terlalu banyak pendaftaran. Coba lagi nanti.")
    limiter.add(_client(request))
    try:
        user = accounts.create_user(db, data.username, data.name, data.password)
    except accounts.AccountError as error:
        raise HTTPException(409, str(error)) from None
    record(db, user.username, "daftar")
    _start_session(request, response, db, user)
    return user


@router.post("/login", response_model=UserOut)
def login(data: Credentials, request: Request, response: Response, db: Db):
    names, addresses = request.app.state.login_limiter, request.app.state.address_limiter
    key, address = f"akun:{data.username}", _client(request)
    if names.blocked(key) or addresses.blocked(address):
        raise HTTPException(429, "Terlalu banyak percobaan. Coba lagi 15 menit lagi.")
    user = accounts.authenticate(db, data.username, data.password)
    if user is None:
        names.add(key)
        addresses.add(address)
        record(db, data.username, "gagal masuk")
        # Dikembalikan, bukan dilempar, supaya catatan auditnya ikut tersimpan.
        return JSONResponse({"detail": "Nama pengguna atau kata sandi salah."}, 401)
    names.reset(key)
    record(db, user.username, "masuk")
    _start_session(request, response, db, user)
    return user


@router.post("/logout", status_code=204)
def logout(request: Request, response: Response, db: Db, user: CurrentUser):
    accounts.close_session(db, request.cookies[COOKIE])
    response.delete_cookie(COOKIE, httponly=True, samesite="strict")


@router.get("/me", response_model=UserOut)
def me(user: CurrentUser):
    return user


@router.post("/password", status_code=204)
def password(data: PasswordChange, request: Request, db: Db, user: CurrentUser):
    limiter, key = request.app.state.login_limiter, f"ganti:{user.id}"
    if limiter.blocked(key):
        raise HTTPException(429, "Terlalu banyak percobaan. Coba lagi 15 menit lagi.")
    try:
        accounts.change_password(db, user, data.old, data.new, request.cookies[COOKIE])
    except accounts.AccountError as error:
        limiter.add(key)
        raise HTTPException(400, str(error)) from None
    record(db, user.username, "ganti kata sandi")


@router.post("/close", status_code=204)
def close(data: Closing, request: Request, response: Response, db: Db, user: CurrentUser):
    """Hapus akun sendiri beserta semua dokumen dan laporannya."""
    limiter, key = request.app.state.login_limiter, f"ganti:{user.id}"
    if limiter.blocked(key):
        raise HTTPException(429, "Terlalu banyak percobaan. Coba lagi 15 menit lagi.")
    try:
        accounts.delete_user(db, user, data.password)
    except accounts.AccountError as error:
        limiter.add(key)
        raise HTTPException(400, str(error)) from None
    record(db, user.username, "hapus akun")
    response.delete_cookie(COOKIE, httponly=True, samesite="strict")
