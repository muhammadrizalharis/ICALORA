import io
import sqlite3
import sys

import pytest
from conftest import PASSWORD

from app import cli


class Pipe(io.TextIOWrapper):
    def __init__(self, content=b""):
        super().__init__(io.BytesIO(content), encoding="utf-8")


@pytest.fixture
def run(tmp_path, monkeypatch):
    """Jalankan perintah dengan masukan tertentu, lalu kembalikan kode keluar dan isi keluarannya."""
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path}/icalora.db")

    def command(*args, content=b""):
        monkeypatch.setattr(sys, "stdin", Pipe(content))
        monkeypatch.setattr(sys, "stdout", out := Pipe())
        code = cli.main(list(args))
        out.flush()
        return code, out.buffer.getvalue()
    return command


def usernames(path):
    with sqlite3.connect(path) as db:
        return [name for name, in db.execute("SELECT username FROM users ORDER BY username")]


def test_command_line_creates_an_admin(run, capsys):
    line = f"{PASSWORD}\n".encode()
    assert run("buat-admin", "sari", "Sari", content=line)[0] == 0
    assert run("buat-admin", "sari", "Sari", content=line)[0] == 1
    assert run("buat-admin", "x", "Sari", content=line)[0] == 1
    assert run("buat-admin", "dewi", "Dewi", content=b"pendek\n")[0] == 1
    assert PASSWORD not in "".join(capsys.readouterr())


def test_backup_and_restore(run, tmp_path):
    line = f"{PASSWORD}\n".encode()
    run("buat-admin", "sari", "Sari", content=line)
    code, copy = run("cadangkan")
    assert code == 0 and copy.startswith(b"SQLite format 3\0")
    run("buat-admin", "dewi", "Dewi", content=line)
    assert usernames(tmp_path / "icalora.db") == ["dewi", "sari"]
    assert run("pulihkan", content=copy)[0] == 0
    assert usernames(tmp_path / "icalora.db") == ["sari"]
    assert [p.name for p in tmp_path.iterdir()] == ["icalora.db"]


@pytest.mark.parametrize("broken", [b"", b"bukan basis data", b"SQLite format 3\0" + b"x" * 5000])
def test_broken_backup_does_not_replace_the_data(run, tmp_path, broken):
    run("buat-admin", "sari", "Sari", content=f"{PASSWORD}\n".encode())
    assert run("pulihkan", content=broken)[0] == 1
    assert usernames(tmp_path / "icalora.db") == ["sari"]
