import pytest


def upload(client, name, raw, **params):
    return client.post("/api/documents/upload", params={"name": name, **params}, content=raw,
                       headers={"Content-Type": "application/octet-stream"})


def test_paste_open_rename_and_delete(ani):
    folder = ani.post("/api/folders", json={"name": "Bab 1"}).json()["id"]
    document = ani.write("Satu dua.\r\nTiga.", title="  Draf  ", folder_id=folder)
    detail = ani.get(f"/api/documents/{document}").json()
    assert (detail["title"], detail["body"], detail["words"], detail["reports"]) == ("Draf", "Satu dua.\nTiga.", 3, 0)
    changed = ani.put(f"/api/documents/{document}", json={"title": "Final", "folder_id": None}).json()
    assert (changed["title"], changed["folder_id"]) == ("Final", None)
    assert ani.delete(f"/api/documents/{document}").status_code == 204
    assert ani.get("/api/documents").json() == []


@pytest.mark.parametrize("name,raw,body", [
    ("bab-1.txt", "Isi é".encode(), "Isi é"),
    ("catatan.MD", b"\xef\xbb\xbf# Judul", "# Judul"),
    ("e\u0301.txt", "cafe\u0301".encode(), "café"),
    ("sisip.txt", "ka\u200bta ru\u00adpa \u202ebalik".encode(), "kata rupa balik"),
    ("halaman.txt", b"satu\x0cdua", "satu\ndua"),
])
def test_uploaded_text_is_read_as_utf8(ani, name, raw, body):
    response = upload(ani, name, raw)
    assert response.status_code == 201
    assert ani.get(f"/api/documents/{response.json()['id']}").json()["body"] == body


@pytest.mark.parametrize("name,raw", [
    ("gambar.txt", b"\x89PNG\r\n\x1a\n\x00\x00"), ("latin.txt", "é".encode("latin-1")), ("utf16.txt", "abc".encode("utf-16")),
    ("biner.txt", b"abc\x00def"), ("kosong.txt", b""), ("tanda.txt", b"... !!!"), ("skrip.html", b"abc"),
    ("tanpa-akhiran", b"abc"), ("a.txt.exe", b"abc"), (".txt", b"abc"), ("a\x00.txt", b"abc"), ("a\u202e.md", b"abc"),
])
def test_anything_else_is_refused(ani, name, raw):
    assert upload(ani, name, raw).status_code == 422
    assert ani.get("/api/documents").json() == []


def test_file_name_never_becomes_a_path(ani):
    for name in ("../../app/main.md", "..\\..\\windows\\main.md", "/root/main.md"):
        assert upload(ani, name, b"abc").json()["title"] == "main"


def test_pasted_text_follows_the_same_rules(ani):
    for body in ("abc\x00", "", "   \n", "!!!"):
        assert ani.post("/api/documents", json={"title": "A", "body": body}).status_code == 422
    broken = b'{"title": "A", "body": "a \\ud800 b"}'
    assert ani.post("/api/documents", content=broken, headers={"Content-Type": "application/json"}).status_code == 422
    for title in ("", "  ", "a\nb", "x" * 121, "a\u202eb"):
        assert ani.post("/api/documents", json={"title": title, "body": "abc"}).status_code == 422


def test_folders_are_named_once_and_keep_their_documents(ani, budi):
    folder = ani.post("/api/folders", json={"name": "Bab 1"}).json()["id"]
    assert ani.post("/api/folders", json={"name": "Bab 1"}).status_code == 409
    assert budi.post("/api/folders", json={"name": "Bab 1"}).status_code == 201
    other = ani.post("/api/folders", json={"name": "Bab 2"}).json()["id"]
    assert ani.put(f"/api/folders/{other}", json={"name": "Bab 1"}).status_code == 409
    assert ani.put(f"/api/folders/{other}", json={"name": "Bab 3"}).json()["name"] == "Bab 3"
    document = ani.write("abc", folder_id=folder)
    assert ani.delete(f"/api/folders/{folder}").status_code == 204
    assert ani.get(f"/api/documents/{document}").json()["folder_id"] is None


def test_other_peoples_things_look_like_they_do_not_exist(ani, budi, sari):
    document = ani.write("milik ani")
    folder = ani.post("/api/folders", json={"name": "Bab 1"}).json()["id"]
    report = ani.report("style", document)["id"]
    for client in (budi, sari):
        for path in (f"documents/{document}", f"folders/{folder}", f"reports/{report}"):
            missing = path.split("/")[0] + "/9999"
            for method in ("GET", "PUT", "DELETE"):
                body = {"title": "x", "name": "x"}
                theirs, none = (client.request(method, f"/api/{p}", json=body) for p in (path, missing))
                assert theirs.status_code == none.status_code in {404, 405}
                assert theirs.json() == none.json()
        assert client.get(f"/api/reports/{report}/download").status_code == 404
        for kind, extra in (("style", {}), ("citations", {}), ("compare", {"others": [client.write("a b")]})):
            assert client.post(f"/api/reports/{kind}", json={"document_id": document, **extra}).status_code == 422
        assert client.post("/api/reports/compare", json={"document_id": client.write("a"), "others": [document]}).status_code == 422
        assert client.post("/api/documents", json={"title": "A", "body": "b", "folder_id": folder}).status_code == 422
        own = client.write("a")
        assert client.put(f"/api/documents/{own}", json={"title": "A", "folder_id": folder}).status_code == 422
        assert all("ani" not in str(client.get(f"/api/{p}").json()) for p in ("documents", "folders", "reports"))
    assert ani.get(f"/api/documents/{document}").status_code == 200


def test_deleted_text_is_gone_from_the_disk(ani, tmp_path):
    """Diperiksa saat aplikasi masih berjalan, bukan setelah berhenti."""
    removed, kept = ani.write("penanda-dihapus " * 2000), ani.write("penanda-disimpan")
    assert b"penanda-dihapus" in (tmp_path / "uji.db").read_bytes()
    ani.delete(f"/api/documents/{removed}")
    stored = b"".join(path.read_bytes() for path in tmp_path.iterdir())
    assert b"penanda-disimpan" in stored and b"penanda-dihapus" not in stored
    assert ani.get(f"/api/documents/{kept}").status_code == 200
