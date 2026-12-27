import re

import pytest
from conftest import PASSWORD, Client
from fastapi.testclient import TestClient
from sqlalchemy import select, update

from app.core.database import now
from app.models import Document, Folder, LoginSession, Report, User


def new_account(client, **changes):
    data = {"username": "dewi", "name": "Dewi Lestari", "password": PASSWORD, **changes}
    return client.post("/api/auth/register", json=data)


def test_register_signs_in_as_a_plain_user(guest):
    response = new_account(guest)
    assert response.status_code == 201
    assert response.json()["role"] == "user"
    assert "password" not in response.text
    assert guest.get("/api/auth/me").json()["username"] == "dewi"


def test_role_cannot_be_chosen_when_registering(guest):
    assert new_account(guest, role="admin").json()["role"] == "user"


@pytest.mark.parametrize("changes", [
    {"username": "ab"}, {"username": "a b c"}, {"username": "../etc"}, {"username": "x" * 33},
    {"name": "<script>"}, {"name": "=1+1"}, {"name": ""}, {"password": "pendek"}, {"password": "x" * 129},
])
def test_invalid_registration(guest, changes):
    assert new_account(guest, **changes).status_code == 422


def test_username_is_unique_and_ignores_case(guest):
    assert new_account(guest, username="ANI").status_code == 409


def test_registration_can_be_closed(make_app):
    app = make_app(allow_registration=False)
    with TestClient(app):
        client = Client(app)
        assert client.get("/api/auth/config").json() == {"allow_registration": False}
        assert new_account(client).status_code == 403


def test_registration_is_limited(guest):
    codes = [new_account(guest, username=f"akun{i}").status_code for i in range(11)]
    assert codes == [201] * 10 + [429]


def test_session_cookie_is_protected(guest):
    cookie = guest.sign_in("ani").headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=strict" in cookie


def test_cookie_is_secure_when_asked(make_app):
    app = make_app(cookie_secure=True)
    with TestClient(app):
        assert "secure" in new_account(Client(app)).headers["set-cookie"].lower()


def test_wrong_password_and_unknown_user_look_the_same(guest):
    wrong, unknown = guest.sign_in("ani", "salah-sekali"), guest.sign_in("tidakada", "salah-sekali")
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()


def test_login_is_blocked_after_five_failures(guest):
    for _ in range(5):
        assert guest.sign_in("ani", "salah-sekali").status_code == 401
    assert guest.sign_in("ani").status_code == 429


def test_one_locked_account_does_not_lock_out_others(guest):
    for _ in range(5):
        guest.sign_in("ani", "salah-sekali")
    assert guest.sign_in("budi").status_code == 200


def test_guessing_across_many_accounts_is_blocked(guest):
    codes = [guest.sign_in(f"tebak{i}", "salah-sekali").status_code for i in range(51)]
    assert codes == [401] * 50 + [429]


def test_logout_ends_the_session_on_the_server(app, ani):
    token = ani.cookies["icalora_session"]
    assert ani.post("/api/auth/logout", json={}).status_code == 204
    stolen = Client(app)
    stolen.cookies.set("icalora_session", token)
    assert stolen.get("/api/auth/me").status_code == 401


def test_expired_session_is_refused(app, ani):
    with app.state.sessions.begin() as db:
        db.execute(update(LoginSession).values(expires_at=now()))
    assert ani.get("/api/auth/me").status_code == 401


def test_database_holds_no_password_or_token(app, ani):
    with app.state.sessions() as db:
        digests = db.scalars(select(LoginSession.digest)).all()
        hashes = db.scalars(select(User.password_hash)).all()
    assert ani.cookies["icalora_session"] not in digests
    assert all(re.fullmatch(r"[0-9a-f]{32}:[0-9a-f]{128}", h) for h in hashes)
    assert len(set(hashes)) == len(hashes)


def test_changing_the_password_ends_other_sessions(app, ani):
    other = Client(app)
    other.sign_in("ani")
    body = {"old": PASSWORD, "new": "kata-sandi-baru"}
    assert ani.post("/api/auth/password", json={**body, "old": "salah-sekali"}).status_code == 400
    assert ani.post("/api/auth/password", json=body).status_code == 204
    assert ani.get("/api/auth/me").status_code == 200
    assert other.get("/api/auth/me").status_code == 401
    assert other.sign_in("ani").status_code == 401
    assert other.sign_in("ani", "kata-sandi-baru").status_code == 200


def test_closing_an_account_removes_everything(app, ani, budi, sari):
    mine, other = ani.write("satu dua tiga"), budi.write("empat lima enam")
    ani.post("/api/folders", json={"name": "Bab 1"})
    ani.post("/api/reports/style", json={"document_id": mine})
    assert ani.post("/api/auth/close", json={"password": "salah-sekali"}).status_code == 400
    assert ani.post("/api/auth/close", json={"password": PASSWORD}).status_code == 204
    assert ani.get("/api/auth/me").status_code == 401
    with app.state.sessions() as db:
        assert db.scalars(select(Document.id)).all() == [other]
        assert db.scalars(select(Folder.id)).all() == db.scalars(select(Report.id)).all() == []
    assert sari.get("/api/manage/audit").json()[0]["action"] == "hapus akun"


def test_last_admin_cannot_close_the_account(sari):
    assert sari.post("/api/auth/close", json={"password": PASSWORD}).status_code == 400
    assert sari.get("/api/auth/me").status_code == 200
