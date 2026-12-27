import pytest
from conftest import Client
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

POLICY = {"max_documents": 1, "max_document_kb": 1, "max_reports": 1, "max_waiting": 1}


def user_id(client, username):
    return next(u["id"] for u in client.get("/api/manage/users").json() if u["username"] == username)


@pytest.mark.parametrize("method,path", [
    ("GET", "/api/manage/users"), ("PUT", "/api/manage/users/1"), ("GET", "/api/manage/policy"),
    ("PUT", "/api/manage/policy"), ("GET", "/api/manage/audit"),
])
def test_admin_pages_are_closed_to_others(guest, ani, method, path):
    assert guest.request(method, path, json={}).status_code == 401
    assert ani.request(method, path, json={}).status_code == 403


def test_every_api_except_the_front_door_needs_a_login(app, guest):
    public = {"/api/health", "/api/auth/config", "/api/auth/login", "/api/auth/register"}
    checked = 0
    for path, methods in app.openapi()["paths"].items():
        for method in methods:
            if path not in public:
                url = path
                for name in ("document_id", "folder_id", "report_id", "user_id", "pair"):
                    url = url.replace(f"{{{name}}}", "1")
                assert "{" not in url, f"isi dulu nilai contoh untuk {path}"
                assert guest.request(method, url, json={}).status_code == 401, f"{method} {path}"
                checked += 1
    assert checked >= 25


def test_policy_applies_immediately(sari, ani, paused):
    assert sari.put("/api/manage/policy", json={**POLICY, "max_documents": 0}).status_code == 422
    assert sari.put("/api/manage/policy", json=POLICY).json() == POLICY
    big = ani.post("/api/documents", json={"title": "Besar", "body": "kata " * 300})
    assert big.status_code == 422 and "1 KB" in big.json()["detail"]
    document = ani.write("satu dua tiga")
    assert "penuh" in ani.post("/api/documents", json={"title": "B", "body": "x"}).json()["detail"]
    assert ani.post("/api/reports/style", json={"document_id": document}).status_code == 201
    assert ani.post("/api/reports/style", json={"document_id": document}).status_code == 422


def test_admin_sees_numbers_but_not_documents(sari, ani):
    document = ani.write("isi yang sangat rahasia", title="Judul rahasia")
    row = next(u for u in sari.get("/api/manage/users").json() if u["username"] == "ani")
    assert (row["documents"], row["kilobytes"], row["reports"]) == (1, 1, 0)
    assert sari.get(f"/api/documents/{document}").status_code == 404
    for path in ("manage/users", "manage/audit", "documents", "reports"):
        assert "rahasia" not in sari.get(f"/api/{path}").text


def test_disabling_a_user_ends_their_session(app, sari, ani):
    url = f"/api/manage/users/{user_id(sari, 'ani')}"
    assert sari.put(url, json={"role": "user", "active": False}).json()["active"] is False
    assert ani.get("/api/auth/me").status_code == 401
    assert Client(app).sign_in("ani").status_code == 401


def test_last_admin_cannot_be_removed(sari):
    me = f"/api/manage/users/{user_id(sari, 'sari')}"
    assert sari.put(me, json={"role": "user", "active": True}).status_code == 409
    assert sari.put(me, json={"role": "admin", "active": False}).status_code == 409
    other = f"/api/manage/users/{user_id(sari, 'budi')}"
    assert sari.put(other, json={"role": "admin", "active": True}).status_code == 200
    assert sari.put(me, json={"role": "user", "active": True}).status_code == 200
    assert sari.get("/api/manage/users").status_code == 403


def test_failed_logins_are_audited_without_the_password(guest, sari):
    guest.sign_in("ani", "salah-sekali")
    entry = sari.get("/api/manage/audit").json()[0]
    assert (entry["actor"], entry["action"]) == ("ani", "gagal masuk")
    assert "salah-sekali" not in sari.get("/api/manage/audit").text


@pytest.mark.parametrize("change", ["UPDATE audit SET actor = 'lain'", "DELETE FROM audit"])
def test_audit_entries_cannot_be_changed(app, guest, change):
    guest.sign_in("ani", "salah-sekali")
    with pytest.raises(IntegrityError, match="catatan audit"), app.state.sessions.begin() as db:
        db.execute(text(change))
