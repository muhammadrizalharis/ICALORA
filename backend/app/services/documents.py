"""Memeriksa dan menyimpan dokumen."""
import re
import unicodedata

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..analysis.text import words
from ..models import Document, Folder, User, get_policy

_BINARY = re.compile(r"[\x00-\x08\x0e-\x1f\x7f]")
_NEW_LINES = re.compile(r"\r\n?|[\x0b\x0c\x85\u2028\u2029]")
# Tanda hubung lunak, spasi tanpa lebar, dan pengatur arah tulisan. Tidak terlihat, tetapi memutus kata.
_INVISIBLE = dict.fromkeys([0xAD, 0xFEFF, *range(0x200B, 0x2010), *range(0x202A, 0x202F), *range(0x2060, 0x2070)])


class DocumentError(ValueError):
    """Pesannya aman ditampilkan ke pengguna."""


def decode(raw: bytes) -> str:
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise DocumentError("Berkas ini bukan teks UTF-8. Simpan ulang sebagai UTF-8, lalu coba lagi.") from None


def clean(text: str) -> str:
    if _BINARY.search(text):
        raise DocumentError("Isinya bukan teks biasa. Yang diterima hanya .txt dan .md.")
    return unicodedata.normalize("NFC", _NEW_LINES.sub("\n", text).translate(_INVISIBLE)).strip("\n")


def check_folder(db: Session, user: User, folder_id: int | None) -> None:
    if folder_id is not None and not db.scalar(
        select(Folder.id).where(Folder.id == folder_id, Folder.owner_id == user.id)
    ):
        raise DocumentError("Folder tidak ditemukan.")


def add(db: Session, user: User, title: str, folder_id: int | None, text: str) -> Document:
    check_folder(db, user, folder_id)
    policy, body = get_policy(db), clean(text)
    size, count = len(body.encode()), len(words(body))
    if size > policy.max_document_kb * 1024:
        raise DocumentError(f"Dokumen terlalu besar. Batasnya {policy.max_document_kb} KB.")
    if not count:
        raise DocumentError("Dokumen ini tidak berisi kata.")
    if db.scalar(select(func.count()).where(Document.owner_id == user.id)) >= policy.max_documents:
        raise DocumentError(f"Koleksi Anda penuh ({policy.max_documents} dokumen). Hapus yang tidak dipakai.")
    document = Document(owner_id=user.id, folder_id=folder_id, title=title, body=body, words=count, bytes=size)
    db.add(document)
    db.flush()
    return document
