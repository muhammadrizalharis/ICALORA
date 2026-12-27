"""Koneksi basis data."""
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


def now() -> datetime:
    """Waktu UTC tanpa zona, karena SQLite tidak menyimpan zona waktu."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def make_engine(url: str) -> Engine:
    engine = create_engine(url)

    @event.listens_for(engine, "connect")
    def connect(connection, _record):
        connection.isolation_level = None  # BEGIN dikirim sendiri di bawah
        connection.execute("PRAGMA busy_timeout = 5000")
        connection.execute("PRAGMA foreign_keys = ON")
        # Dokumen yang dihapus harus benar-benar hilang: ruangnya ditimpa nol. Mode WAL tidak dipakai, karena
        # isi lama bisa bertahan lama di berkas -wal.
        connection.execute("PRAGMA journal_mode = DELETE")
        connection.execute("PRAGMA secure_delete = ON")

    @event.listens_for(engine, "begin")
    def begin(connection):
        # Kunci tulis diambil sejak awal, sehingga "periksa batas lalu simpan" tidak bisa disela.
        connection.exec_driver_sql("BEGIN IMMEDIATE")

    return engine


def prepare(engine: Engine) -> None:
    """Buat tabel dan pemicu yang belum ada."""
    Base.metadata.create_all(engine)
    connection = engine.raw_connection()
    connection.executescript((Path(__file__).parent / "pemicu.sql").read_text(encoding="utf-8"))
    connection.close()
