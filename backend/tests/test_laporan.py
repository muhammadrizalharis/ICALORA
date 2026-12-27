import re
from html.parser import HTMLParser

import pytest

SHARED = "potongan ini sengaja dibuat sama persis di kedua dokumen supaya mudah ditemukan"
ATTACK = "<script>alert(1)</script> <img src=x onerror=alert(1)> | [klik](javascript:alert(1)) `kode`"


def test_compare_marks_the_same_passage_on_both_sides(ani):
    mine = ani.write(f"😀 Pembuka yang berbeda. {SHARED.capitalize()}. Penutup lain.")
    theirs = ani.write(f"Awal milik sumber, {SHARED}, lalu selesai.")
    report = ani.report("compare", mine, others=[theirs])
    assert report["status"] == "done" and report["result"]["same_words"] == 12
    assert "passages" not in report["result"]["pairs"][0]
    pair = ani.get(f"/api/reports/{report['id']}/pairs/0").json()
    for side, document in (("left", mine), ("right", theirs)):
        body = ani.get(f"/api/documents/{document}").json()["body"]
        assert "".join(piece["text"] for piece in pair[side]) == body
        assert [piece["text"].casefold() for piece in pair[side] if piece["match"] == 1] == [SHARED]


def test_left_out_parts_are_shown_as_left_out(ani):
    mine = ani.write(f'Ia menulis "{SHARED}".\n\nDaftar Pustaka\nSantoso, B. (2020). Judul. Penerbit.')
    theirs = ani.write(SHARED)
    report = ani.report("compare", mine, others=[theirs])
    assert report["result"]["percent"] == 0
    left = ani.get(f"/api/reports/{report['id']}/pairs/0").json()["left"]
    assert [piece["text"][:8] for piece in left if piece["skipped"]] == ['"potonga', "Daftar P"]
    counted = ani.report("compare", mine, others=[theirs], skip_quotes=False, skip_references=False)
    assert counted["result"]["same_words"] == 12


@pytest.mark.parametrize("changes", [
    {"others": []}, {"others": list(range(2, 13))}, {"others": [1]}, {"others": [2, 2]}, {"others": [99]},
    {"min_words": 4}, {"min_words": 21},
])
def test_wrong_requests_are_refused(ani, changes):
    first, second = ani.write("a b c"), ani.write("d e f")
    body = {"document_id": first, "others": [second], **changes}
    assert ani.post("/api/reports/compare", json=body).status_code == 422
    assert ani.get("/api/reports").json() == []


def test_pages_filters_and_missing_pairs(ani, paused):
    document = ani.write("a b c")
    ids = [ani.post(f"/api/reports/{kind}", json={"document_id": document}).json()["id"] for kind in ("style", "citations", "style")]
    assert [r["id"] for r in ani.get("/api/reports?limit=2").json()] == ids[:0:-1]
    assert [r["id"] for r in ani.get(f"/api/reports?before={ids[1]}").json()] == ids[:1]
    assert [r["id"] for r in ani.get("/api/reports?kind=citations").json()] == [ids[1]]
    assert ani.get(f"/api/reports/{ids[0]}/download").status_code == 404
    assert ani.get(f"/api/reports/{ids[0]}/pairs/0").status_code == 404


def test_deleting_a_document_deletes_its_reports(ani):
    first, second, third = (ani.write(f"tulisan nomor {i}") for i in range(3))
    kept = ani.report("style", first)["id"]
    ani.report("compare", first, others=[second, third])
    assert ani.get(f"/api/documents/{third}").json()["reports"] == 1
    assert ani.delete(f"/api/documents/{third}").status_code == 204
    assert [r["id"] for r in ani.get("/api/reports").json()] == [kept]
    assert ani.delete(f"/api/reports/{kept}").status_code == 204
    assert ani.get(f"/api/reports/{kept}").status_code == 404


def test_waiting_reports_are_limited(ani, paused):
    document = ani.write("a b c")
    codes = [ani.post("/api/reports/style", json={"document_id": document}).status_code for _ in range(6)]
    assert codes == [201] * 5 + [422]


class Tags(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.found = set()
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        self.found.add(tag)
        assert not any(name.startswith("on") or "javascript" in (value or "") for name, value in attrs)


def test_downloads_neutralise_user_text(ani):
    text = f"{ATTACK} {SHARED}\n\n(Santoso<b>, 2020) {ATTACK}\n\nReferensi\nSantoso, B. (2020). {ATTACK}"
    mine, theirs = ani.write(text, title=ATTACK), ani.write(text, title=ATTACK)
    reports = [ani.report("compare", mine, others=[theirs], skip_references=False)["id"],
               ani.report("citations", mine)["id"], ani.report("style", mine)["id"]]
    for report in reports:
        html = ani.get(f"/api/reports/{report}/download?format=html")
        assert html.headers["content-disposition"] == f'attachment; filename="laporan-{report}.html"'
        assert Tags(html.text).found <= {"html", "head", "meta", "title", "style", "body", "h1", "h2", "p", "table", "tr", "th", "td"}
        markdown = ani.get(f"/api/reports/{report}/download?format=md")
        assert markdown.headers["content-type"].startswith("text/markdown")
        assert "<" not in markdown.text and "](" not in markdown.text.replace("\\](", "")
        columns = [len(re.findall(r"(?<!\\)\|", line)) for line in markdown.text.splitlines() if line.startswith("|")]
        assert columns and set(columns) <= {3, 4, 5}
    assert ani.get(f"/api/reports/{reports[0]}/download?format=exe").status_code == 422
