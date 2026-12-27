"""Percobaan serangan sederhana terhadap container yang sedang berjalan. Semuanya harus ditolak."""
import json
import os
import socket
from http.client import HTTPConnection
from urllib.parse import urlsplit

import pytest

ALAMAT = urlsplit(os.environ["ALAMAT"])
WAJIB = {"X-Requested-With": "icalora", "Content-Type": "application/json"}


def kirim(metode: str, jalur: str, isi: object = None, cookie: str = "", **header: str):
    """http.client mengirim jalur apa adanya, tanpa merapikan "..", seperti alat penyerang."""
    koneksi = HTTPConnection(ALAMAT.hostname, ALAMAT.port, timeout=20)
    badan = isi if isinstance(isi, bytes | None) else json.dumps(isi).encode()
    semua = {**WAJIB, "Cookie": cookie, **{k.replace("_", "-"): v for k, v in header.items()}}
    koneksi.request(metode, jalur, badan, {k: v for k, v in semua.items() if v})
    jawaban = koneksi.getresponse()
    jawaban.isi = jawaban.read()
    koneksi.close()
    return jawaban


def akun(nama: str) -> str:
    jawaban = kirim("POST", "/api/auth/register", {"username": nama, "name": "Penyerang", "password": "kata-sandi-uji", "role": "admin"})
    assert jawaban.status == 201 and json.loads(jawaban.isi)["role"] == "user"
    return jawaban.headers["Set-Cookie"].split(";")[0]


@pytest.fixture(scope="module")
def korban() -> tuple[str, int]:
    cookie = akun("korban")
    dokumen = json.loads(kirim("POST", "/api/documents", {"title": "Rahasia", "body": "isi rahasia korban"}, cookie).isi)
    return cookie, dokumen["id"]


@pytest.fixture(scope="module")
def penyerang() -> str:
    return akun("penyerang")


@pytest.mark.parametrize("jalur", [
    "/../app/main.py", "/..%2f..%2fapp/main.py", "/%2e%2e/%2e%2e/data/icalora.db", "/assets/../../app/cli.py",
    "/....//....//data/icalora.db", "/%00", "//app/main.py", "/..\\..\\data\\icalora.db",
])
def test_jalur_keluar_folder(jalur):
    jawaban = kirim("GET", jalur)
    assert jawaban.status in {400, 404}
    assert b"SQLite" not in jawaban.isi and b"import" not in jawaban.isi


def test_host_palsu():
    assert kirim("GET", "/api/health", Host="jahat.example").status == 400


def test_tanpa_header_wajib(penyerang):
    for header in ("", "XMLHttpRequest"):
        assert kirim("POST", "/api/documents", {"title": "A", "body": "b"}, penyerang, **{"X-Requested-With": header}).status == 403


def test_isi_terlalu_besar(penyerang):
    assert kirim("POST", "/api/folders", b"x" * 70_000, penyerang).status == 413
    assert kirim("POST", "/api/documents", b"x" * 2_000_000, penyerang).status == 413
    terlalu_panjang = {"title": "A", "body": "kata " * 60_000}
    assert kirim("POST", "/api/documents", terlalu_panjang, penyerang).status == 422


def test_ukuran_ganda():
    """Content-Length dan Transfer-Encoding sekaligus, cara umum untuk menyelundupkan permintaan."""
    with socket.create_connection((ALAMAT.hostname, ALAMAT.port), timeout=10) as soket:
        soket.sendall(b"POST /api/auth/login HTTP/1.1\r\nHost: localhost\r\nX-Requested-With: icalora\r\n"
                      b"Content-Type: application/json\r\nContent-Length: 10\r\nTransfer-Encoding: chunked\r\n\r\n0\r\n\r\n")
        assert soket.recv(100).split()[1] in {b"400", b"411"}


def test_data_orang_lain(korban, penyerang):
    _, dokumen = korban
    for metode, jalur in (("GET", f"/api/documents/{dokumen}"), ("DELETE", f"/api/documents/{dokumen}"),
                          ("PUT", f"/api/documents/{dokumen}"), ("GET", "/api/documents/999999")):
        jawaban = kirim(metode, jalur, {"title": "Direbut"}, penyerang)
        assert jawaban.status == 404 and b"Rahasia" not in jawaban.isi
    assert kirim("POST", "/api/reports/style", {"document_id": dokumen}, penyerang).status == 422
    assert kirim("GET", f"/api/documents/{dokumen}", cookie=korban[0]).status == 200


def test_halaman_admin(penyerang):
    for jalur in ("/api/manage/users", "/api/manage/audit", "/api/manage/policy"):
        assert kirim("GET", jalur, cookie=penyerang).status == 403
        assert kirim("GET", jalur).status == 401
    assert kirim("PUT", "/api/manage/users/1", {"role": "admin", "active": True}, penyerang).status == 403


@pytest.mark.parametrize("isi", ["' OR 1=1 --", "admin'--", "\" OR \"\"=\""])
def test_sisipan_sql(isi):
    assert kirim("POST", "/api/auth/login", {"username": isi, "password": isi}).status == 422
    assert kirim("GET", f"/api/reports?before={isi.replace(' ', '%20')}", cookie="icalora_session=" + isi.replace(" ", "")).status == 401


def test_header_pelindung():
    for jalur in ("/", "/api/health", "/tidak-ada"):
        header = kirim("GET", jalur).headers
        assert "default-src 'self'" in header["Content-Security-Policy"] and "unsafe" not in header["Content-Security-Policy"]
        assert header["X-Frame-Options"] == "DENY" and header["X-Content-Type-Options"] == "nosniff"
        assert "Server" not in header and "Access-Control-Allow-Origin" not in header
