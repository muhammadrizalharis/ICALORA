"""Hitungan pemakaian untuk dasbor dan halaman admin."""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..models import Document, Folder, Report, User, get_policy


def overview(db: Session, user: User) -> dict:
    documents, words = db.execute(
        select(func.count(), func.coalesce(func.sum(Document.words), 0)).where(Document.owner_id == user.id)
    ).one()
    policy = get_policy(db)
    return {
        "documents": documents,
        "words": words,
        "folders": db.scalar(select(func.count()).where(Folder.owner_id == user.id)),
        "reports": db.scalar(select(func.count()).where(Report.owner_id == user.id)),
        "limits": {
            "documents": policy.max_documents, "document_kb": policy.max_document_kb, "reports": policy.max_reports,
        },
    }


def by_user(db: Session) -> list[dict]:
    """Jumlah dan ukuran saja. Judul dan isi dokumen tidak pernah ikut."""
    stored = {
        owner: (count, size) for owner, count, size in db.execute(
            select(Document.owner_id, func.count(), func.sum(Document.bytes)).group_by(Document.owner_id)
        )
    }
    reports = dict(map(tuple, db.execute(select(Report.owner_id, func.count()).group_by(Report.owner_id))))
    rows = []
    for user in db.scalars(select(User).order_by(User.username)):
        count, size = stored.get(user.id, (0, 0))
        details = {name: getattr(user, name) for name in ("id", "username", "name", "role", "active", "created_at")}
        rows.append({**details, "documents": count, "kilobytes": -(-size // 1024), "reports": reports.get(user.id, 0)})
    return rows
