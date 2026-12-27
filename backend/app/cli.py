"""Perintah pengelola, dijalankan di komputer tempat aplikasi berada.

    python -m app.cli buat-admin NAMA_PENGGUNA "Nama Lengkap"
    python -m app.cli cadangkan > salinan.db
    python -m app.cli pulihkan < salinan.db
"""
import argparse
import getpass
import os
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from pydantic import ValidationError
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from .core.config import load
from .core.database import make_engine, prepare
from .models import Role, record
from .schemas.account import Registration
from .services.accounts import AccountError, create_user


def create_admin(username: str, name: str) -> str:
    # Kata sandi diketik, bukan ditulis di perintah, supaya tidak tersimpan di riwayat terminal.
    password = getpass.getpass("Kata sandi (min. 10 huruf): ") if sys.stdin.isatty() else sys.stdin.readline().strip()
    try:
        data = Registration(username=username, name=name, password=password)
    except ValidationError as error:
        raise AccountError("Belum benar: " + ", ".join(str(e["loc"][0]) for e in error.errors())) from None
    engine = make_engine(load().database_url)
    prepare(engine)
    with sessionmaker(engine).begin() as db:
        create_user(db, data.username, data.name, data.password, Role.ADMIN)
        record(db, data.username, "admin dibuat", "lewat terminal")
    return f"Admin {data.username} siap dipakai."


def _copy(source: Path, target: Path, mode: str) -> None:
    """Fitur backup SQLite menghasilkan salinan yang utuh walau ada yang sedang menulis."""
    with (closing(sqlite3.connect(f"{source.resolve().as_uri()}?{mode}", uri=True)) as old,
          closing(sqlite3.connect(target)) as new):
        old.backup(new)
        if new.execute("PRAGMA integrity_check").fetchone() != ("ok",):
            raise sqlite3.DatabaseError("isinya rusak")
        new.execute("SELECT count(*) FROM users")


def backup(database: Path) -> str:
    temporary = database.with_suffix(".salinan")
    try:
        _copy(database, temporary, "mode=ro")
        sys.stdout.buffer.write(temporary.read_bytes())
    finally:
        temporary.unlink(missing_ok=True)
    return "Cadangan selesai."


def restore(database: Path) -> str:
    """Isi baru diperiksa lebih dulu, jadi berkas yang rusak tidak menggantikan data yang ada."""
    received, checked = database.with_suffix(".masuk"), database.with_suffix(".baru")
    try:
        received.write_bytes(sys.stdin.buffer.read())
        _copy(received, checked, "immutable=1")
        # Jurnal dari penghentian mendadak milik basis data lama, dan akan merusak yang baru.
        Path(f"{database}-journal").unlink(missing_ok=True)
        checked.replace(database)
    finally:
        received.unlink(missing_ok=True)
        checked.unlink(missing_ok=True)
    return "Pemulihan selesai."


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pengelolaan ICALORA")
    commands = parser.add_subparsers(dest="command", required=True)
    admin = commands.add_parser("buat-admin", help="membuat akun admin")
    admin.add_argument("username")
    admin.add_argument("name")
    commands.add_parser("cadangkan", help="menulis salinan basis data ke keluaran standar")
    commands.add_parser("pulihkan", help="mengganti basis data dari masukan standar; hentikan aplikasi lebih dulu")
    args = parser.parse_args(argv)
    os.umask(0o077)
    database = Path(make_url(load().database_url).database or "")
    try:
        if args.command == "buat-admin":
            message = create_admin(args.username, args.name)
        else:
            message = {"cadangkan": backup, "pulihkan": restore}[args.command](database)
    except (AccountError, sqlite3.Error) as error:
        print(f"Gagal: {error}", file=sys.stderr)
        return 1
    print(message, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
