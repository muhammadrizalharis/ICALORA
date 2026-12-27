"""Koleksi dokumen dan foldernya. Setiap orang hanya melihat miliknya, termasuk admin."""
from pathlib import PurePath
from typing import Annotated

from fastapi import APIRouter, Body, HTTPException, Query
from pydantic import TypeAdapter, ValidationError
from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError

from ..models import Document, Folder, Report, ReportDocument, User
from ..schemas.document import (
    DocumentDetail, DocumentIn, DocumentOut, DocumentUpdate, FolderIn, FolderOut, Title,
)
from ..services import documents as service
from .deps import CurrentUser, Db

router = APIRouter(prefix="/api", tags=["dokumen"])
MAX_FOLDERS = 100


def _find(db: Db, user: User, model: type, item_id: int):
    item = db.scalar(select(model).where(model.id == item_id, model.owner_id == user.id))
    if item is None:
        # Sama untuk "tidak ada" dan "milik orang lain", supaya nomornya tidak bisa ditebak-tebak.
        raise HTTPException(404, "Tidak ditemukan.")
    return item


def _add(db: Db, user: User, title: str, folder_id: int | None, body: str) -> Document:
    try:
        return service.add(db, user, title, folder_id, body)
    except service.DocumentError as error:
        raise HTTPException(422, str(error)) from None


def _save_folder(db: Db, folder: Folder) -> Folder:
    db.add(folder)
    try:
        db.flush()
    except IntegrityError:
        raise HTTPException(409, "Folder dengan nama ini sudah ada.") from None
    return folder


@router.get("/folders", response_model=list[FolderOut])
def folders(db: Db, user: CurrentUser):
    return db.scalars(select(Folder).where(Folder.owner_id == user.id).order_by(Folder.name)).all()


@router.post("/folders", response_model=FolderOut, status_code=201)
def create_folder(data: FolderIn, db: Db, user: CurrentUser):
    if db.scalar(select(func.count()).where(Folder.owner_id == user.id)) >= MAX_FOLDERS:
        raise HTTPException(422, f"Paling banyak {MAX_FOLDERS} folder.")
    return _save_folder(db, Folder(owner_id=user.id, name=data.name))


@router.put("/folders/{folder_id}", response_model=FolderOut)
def rename_folder(folder_id: int, data: FolderIn, db: Db, user: CurrentUser):
    folder = _find(db, user, Folder, folder_id)
    folder.name = data.name
    return _save_folder(db, folder)


@router.delete("/folders/{folder_id}", status_code=204)
def delete_folder(folder_id: int, db: Db, user: CurrentUser):
    """Dokumen di dalamnya tidak ikut terhapus."""
    db.delete(_find(db, user, Folder, folder_id))


@router.get("/documents", response_model=list[DocumentOut])
def documents(db: Db, user: CurrentUser):
    return db.scalars(select(Document).where(Document.owner_id == user.id).order_by(Document.id.desc())).all()


@router.post("/documents", response_model=DocumentOut, status_code=201)
def paste(data: DocumentIn, db: Db, user: CurrentUser):
    return _add(db, user, data.title, data.folder_id, data.body)


@router.post("/documents/upload", response_model=DocumentOut, status_code=201)
def upload(db: Db, user: CurrentUser, raw: Annotated[bytes, Body(media_type="application/octet-stream")],
           name: str = Query(max_length=255), folder_id: int | None = None):
    """Isi berkas dikirim apa adanya. Namanya hanya dipakai sebagai judul, tidak pernah sebagai letak berkas."""
    file = PurePath(name.replace("\\", "/"))
    if file.suffix.lower() not in {".txt", ".md"}:
        raise HTTPException(422, "Yang diterima hanya berkas .txt dan .md.")
    try:
        title = TypeAdapter(Title).validate_python(file.stem[:120])
        return _add(db, user, title, folder_id, service.decode(raw))
    except ValidationError:
        raise HTTPException(422, "Nama berkasnya tidak bisa dipakai sebagai judul. Ganti namanya dulu.") from None
    except service.DocumentError as error:
        raise HTTPException(422, str(error)) from None


@router.get("/documents/{document_id}", response_model=DocumentDetail)
def detail(document_id: int, db: Db, user: CurrentUser) -> dict:
    document = _find(db, user, Document, document_id)
    used = select(func.count(ReportDocument.report_id.distinct())).where(ReportDocument.document_id == document.id)
    fields = DocumentOut.model_validate(document).model_dump()
    return {**fields, "body": document.body, "reports": db.scalar(used)}


@router.put("/documents/{document_id}", response_model=DocumentOut)
def update_document(document_id: int, data: DocumentUpdate, db: Db, user: CurrentUser):
    document = _find(db, user, Document, document_id)
    try:
        service.check_folder(db, user, data.folder_id)
    except service.DocumentError as error:
        raise HTTPException(422, str(error)) from None
    document.title, document.folder_id = data.title, data.folder_id
    return document


@router.delete("/documents/{document_id}", status_code=204)
def delete_document(document_id: int, db: Db, user: CurrentUser):
    """Laporan yang memakainya ikut terhapus, karena tidak bisa ditampilkan lagi tanpa teksnya."""
    document = _find(db, user, Document, document_id)
    using = select(ReportDocument.report_id).where(ReportDocument.document_id == document.id)
    db.execute(delete(Report).where(Report.id.in_(using)))
    db.delete(document)
