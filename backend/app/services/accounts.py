"""Pembuatan akun, masuk, dan sesi."""
from datetime import timedelta

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from ..core.database import now
from ..core.security import hash_password, new_token, token_digest, verify_password
from ..models import LoginSession, Role, User


class AccountError(ValueError):
    """Pesannya aman ditampilkan ke pengguna."""


def create_user(db: Session, username: str, name: str, password: str, role: Role = Role.USER) -> User:
    if db.scalar(select(User.id).where(User.username == username)):
        raise AccountError("Nama pengguna sudah dipakai.")
    user = User(username=username, name=name, password_hash=hash_password(password), role=role)
    db.add(user)
    db.flush()
    return user


def authenticate(db: Session, username: str, password: str) -> User | None:
    user = db.scalar(select(User).where(User.username == username))
    valid = verify_password(password, user.password_hash if user else None)
    return user if valid and user.active else None


def open_session(db: Session, user: User, hours: int) -> str:
    db.execute(delete(LoginSession).where(LoginSession.expires_at < now()))
    token = new_token()
    db.add(LoginSession(digest=token_digest(token), user_id=user.id, expires_at=now() + timedelta(hours=hours)))
    return token


def session_user(db: Session, token: str) -> User | None:
    session = db.get(LoginSession, token_digest(token))
    if session is None or session.expires_at < now() or not session.user.active:
        return None
    return session.user


def close_session(db: Session, token: str) -> None:
    db.execute(delete(LoginSession).where(LoginSession.digest == token_digest(token)))


def close_sessions(db: Session, user_id: int, keep: str | None = None) -> None:
    query = delete(LoginSession).where(LoginSession.user_id == user_id)
    if keep:
        query = query.where(LoginSession.digest != token_digest(keep))
    db.execute(query)


def change_password(db: Session, user: User, old: str, new: str, token: str) -> None:
    if not verify_password(old, user.password_hash):
        raise AccountError("Kata sandi lama salah.")
    user.password_hash = hash_password(new)
    close_sessions(db, user.id, keep=token)


def _keep_an_admin(db: Session, user: User) -> None:
    others = select(func.count()).where(User.role == Role.ADMIN, User.active, User.id != user.id)
    if user.role == Role.ADMIN and user.active and not db.scalar(others):
        raise AccountError("Harus ada paling sedikit satu admin yang aktif.")


def delete_user(db: Session, user: User, password: str) -> None:
    if not verify_password(password, user.password_hash):
        raise AccountError("Kata sandi salah.")
    _keep_an_admin(db, user)
    db.execute(delete(User).where(User.id == user.id))


def update_user(db: Session, user: User, role: Role, active: bool) -> None:
    if role != Role.ADMIN or not active:
        _keep_an_admin(db, user)
    user.role, user.active = role, active
    if not active:
        close_sessions(db, user.id)
