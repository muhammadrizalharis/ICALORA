import dataclasses
import time

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app
from app.models import Role
from app.services.accounts import create_user

PASSWORD = "kata-sandi-uji"


class Client(TestClient):
    """Peramban satu pengguna: header wajib ikut terkirim dan cookie tersimpan."""

    def __init__(self, app):
        super().__init__(app, headers={"X-Requested-With": "icalora"})

    def sign_in(self, username, password=PASSWORD):
        return self.post("/api/auth/login", json={"username": username, "password": password})

    def write(self, body, title="Tulisan", folder_id=None):
        response = self.post("/api/documents", json={"title": title, "body": body, "folder_id": folder_id})
        assert response.status_code == 201, response.text
        return response.json()["id"]

    def report(self, kind, document_id, **options):
        """Buat laporan dan tunggu sampai selesai."""
        response = self.post(f"/api/reports/{kind}", json={"document_id": document_id, **options})
        assert response.status_code == 201, response.text
        return self.wait(response.json()["id"])

    def wait(self, report_id):
        for _ in range(300):
            report = self.get(f"/api/reports/{report_id}").json()
            if report["status"] in {"done", "failed"}:
                return report
            time.sleep(0.05)
        raise AssertionError(f"laporan {report_id} masih {report['status']}")


@pytest.fixture
def settings(tmp_path):
    return Settings(database_url=f"sqlite:///{tmp_path}/uji.db", allowed_hosts=("testserver",))


@pytest.fixture
def make_app(settings):
    def build(**changes):
        app = create_app(dataclasses.replace(settings, **changes))
        app.state.worker.interval = 0.05
        return app
    return build


@pytest.fixture
def paused():
    """Minta fixture ini supaya laporan tetap menunggu dan antreannya bisa diperiksa."""


@pytest.fixture
def app(make_app, request):
    """Aplikasi dengan akun ani, budi (pengguna), dan sari (admin)."""
    app = make_app(parallel=0 if "paused" in request.fixturenames else 2)
    with TestClient(app):
        with app.state.sessions.begin() as db:
            for username, role in (("ani", Role.USER), ("budi", Role.USER), ("sari", Role.ADMIN)):
                create_user(db, username, username.title(), PASSWORD, role)
        yield app


def signed_in(app, username):
    client = Client(app)
    assert client.sign_in(username).status_code == 200
    return client


@pytest.fixture
def ani(app):
    return signed_in(app, "ani")


@pytest.fixture
def budi(app):
    return signed_in(app, "budi")


@pytest.fixture
def sari(app):
    return signed_in(app, "sari")


@pytest.fixture
def guest(app):
    return Client(app)
