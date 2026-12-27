"""Pengelolaan pengguna, batas pemakaian, dan catatan audit. Khusus admin, dan tidak memuat isi dokumen siapa pun."""
from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select

from ..models import AuditEntry, Policy, User, get_policy, record
from ..schemas.account import UserOut, UserUpdate
from ..schemas.admin import AuditOut, PolicyData, UserRow
from ..services import accounts, usage
from .deps import AdminUser, Db

router = APIRouter(prefix="/api/manage", tags=["admin"])


@router.get("/users", response_model=list[UserRow])
def users(db: Db, _admin: AdminUser):
    return usage.by_user(db)


@router.put("/users/{user_id}", response_model=UserOut)
def update_user(user_id: int, data: UserUpdate, db: Db, admin: AdminUser):
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(404, "Pengguna tidak ditemukan.")
    try:
        accounts.update_user(db, user, data.role, data.active)
    except accounts.AccountError as error:
        raise HTTPException(409, str(error)) from None
    record(db, admin.username, "ubah pengguna", f"{user.username}: {data.role}, {'aktif' if data.active else 'nonaktif'}")
    return user


@router.get("/policy", response_model=PolicyData)
def policy(db: Db, _admin: AdminUser) -> Policy:
    return get_policy(db)


@router.put("/policy", response_model=PolicyData)
def update_policy(data: PolicyData, db: Db, admin: AdminUser) -> Policy:
    current = get_policy(db)
    for name, value in data.model_dump().items():
        setattr(current, name, value)
    record(db, admin.username, "ubah batas", ", ".join(f"{k}={v}" for k, v in data.model_dump().items()))
    return current


@router.get("/audit", response_model=list[AuditOut])
def audit(db: Db, _admin: AdminUser, limit: int = Query(100, ge=1, le=500)):
    return db.scalars(select(AuditEntry).order_by(AuditEntry.id.desc()).limit(limit)).all()
