from sqlalchemy.orm import Mapped, Session, mapped_column

from ..core.database import Base


class Policy(Base):
    """Batas pemakaian yang berlaku untuk semua pengguna. Selalu satu baris."""

    __tablename__ = "policy"

    id: Mapped[int] = mapped_column(primary_key=True, default=1)
    max_documents: Mapped[int] = mapped_column(default=50)
    max_document_kb: Mapped[int] = mapped_column(default=200)
    max_reports: Mapped[int] = mapped_column(default=100)
    max_waiting: Mapped[int] = mapped_column(default=5)


def get_policy(db: Session) -> Policy:
    policy = db.get(Policy, 1)
    if policy is None:
        policy = Policy(id=1)
        db.add(policy)
        db.flush()
    return policy
