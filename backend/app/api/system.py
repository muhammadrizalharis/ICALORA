"""Keadaan aplikasi dan ringkasan koleksi pengguna."""
from fastapi import APIRouter

from ..services import usage
from .deps import CurrentUser, Db

router = APIRouter(prefix="/api", tags=["sistem"])


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.get("/overview")
def overview(db: Db, user: CurrentUser) -> dict:
    return usage.overview(db, user)
