import pytest

from app.analysis.bibliography import read_entries
from app.analysis.citations import by_name, by_number, check


def labels(text):
    return [c.label for c in by_name(text)]


@pytest.mark.parametrize("text,expected", [
    ("Benar (Santoso, 2020).", ["Santoso, 2020"]),
    ("Benar (lihat Santoso & Dewi, 2020, hlm. 5; Rahman dkk., 2019a).", ["Santoso & Dewi, 2020", "Rahman dkk., 2019a"]),
    ("Menurut Santoso dan Dewi (2020), itu benar.", ["Santoso dan Dewi, 2020"]),
    ("Dalam uji lain, Rahman et al. (2019, 2021) setuju.", ["Rahman et al., 2019", "Rahman et al., 2021"]),
    ("Selesai. Santoso (2020) setuju.", ["Santoso, 2020"]),
    ("Kementerian Contoh (2021) dan (van der Berg, t.t.)", ["Kementerian Contoh, 2021", "van der Berg, t.t."]),
    ("Pada tahun lalu (2020), (Januari 2020), (Tabel 2, 2020), Periode (2019–2020), dan (sekitar 2020).", []),
])
def test_author_year_citations(text, expected):
    assert labels(text) == expected


def test_numbered_citations():
    text = "Satu [1], dua [2, 4], rentang [6-8], pasangan [9]–[11], indeks x[0], [2020], dan [1-999999999999]."
    numbers = [c.number for c in by_number(text)]
    assert {1, 2, 4, 6, 7, 8, 9, 10, 11} <= set(numbers)
    assert 0 not in numbers and 2020 not in numbers and len(numbers) < 100


APA = """Hal ini benar (Santoso, 2020; Dewi, 2018). Menurut Rahmat (2019), berbeda. {isi}

Daftar Pustaka

Santoso, B. (2020). Judul pertama. Jurnal Karangan, 1(2), 3–4.
Dewi, C. (2017). Judul kedua. Penerbit Karangan.
Rahman, A. (2019). Judul ketiga.
Badan Contoh Nasional. (2021). Pedoman. Penerbit Karangan.
"""


def found(text, **options):
    result = check(text, **options)
    return {c["label"]: (c["status"], c["note"]) for c in result["citations"]}, result


def test_missing_wrong_year_and_typo_get_a_hint():
    citations, result = found(APA.format(isi="(BCN, 2021)"))
    assert citations["Santoso, 2020"] == citations["BCN, 2021"] == ("ok", "")
    assert citations["Dewi, 2018"] == ("missing", "Nama ini ada di daftar pustaka, tetapi tahunnya 2017.")
    assert citations["Rahmat, 2019"][0] == "missing" and "Rahman" in citations["Rahmat, 2019"][1]
    assert result["entries"][2]["missing"] == ["sumber"]
    assert result["totals"] == {"citations": 4, "unmatched": 2, "ambiguous": 0, "entries": 4, "uncited": 2, "incomplete": 1}


def test_same_author_and_year_needs_a_letter():
    text = "A (Santoso, 2020) dan (Santoso, 2020b).\n\nReferensi\n\nSantoso, B. (2020a). Satu dua. X.\n\nSantoso, B. (2020b). Tiga empat. Y."
    citations, _ = found(text)
    assert citations["Santoso, 2020"][0] == "ambiguous" and citations["Santoso, 2020b"][0] == "ok"


def test_second_author_tells_them_apart():
    text = ("(Santoso & Dewi, 2020)\n\nReferensi\n\nSantoso, B., & Rahman, A. (2020). Satu dua. X.\n\n"
            "Santoso, B., & Dewi, C. (2020). Tiga empat. Y.")
    citations, result = found(text)
    assert citations["Santoso & Dewi, 2020"][0] == "ok"
    assert [e["cited"] for e in result["entries"]] == [0, 1]


def test_numbered_list_with_wrapped_lines_and_repeats():
    text = """Lihat [1], [3], dan [5].

Referensi
[1] B. Santoso, "Judul satu," Jurnal
    Karangan, 2020.
[2] C. Dewi, Judul Buku. Makassar: Penerbit, 2019.
[3] A. Rahman, "Tanpa sumber," 2018.
[3] A. Rahman, "Nomor kembar," Jurnal Karangan.
[4] B. Santoso, "Judul satu," Jurnal Karangan, 2020.
"""
    citations, result = found(text)
    assert result["style"] == "number"
    assert [citations[f"[{n}]"][0] for n in (1, 3, 5)] == ["ok", "ambiguous", "missing"]
    assert [e["missing"] for e in result["entries"]] == [[], [], ["sumber"], ["tahun"], []]
    assert result["entries"][4]["same_as"] == 1


def test_document_without_a_reference_list():
    citations, result = found("Benar (Santoso, 2020).")
    assert not result["has_references"] and citations["Santoso, 2020"][0] == "missing"


def test_style_can_be_forced():
    assert found(APA.format(isi="[1]"), style="number")[1]["totals"]["citations"] == 1


@pytest.mark.parametrize("entry,year,missing", [
    ("Santoso, B. 2020. Judul buku. Penerbit.", "2020", ()),
    ("Santoso, Budi. Judul Buku Panjang. Penerbit, 2020.", "2020", ()),
    ("Santoso, B. (t.t.). Judul buku. Penerbit.", "t.t.", ()),
    ("(2020). Judul buku. Penerbit.", "2020", ("penulis",)),
    ("Santoso, B. (2020).", "2020", ("judul", "sumber")),
    ("Santoso, B. Judul buku panjang. Penerbit.", "", ("tahun",)),
])
def test_incomplete_entries(entry, year, missing):
    [read] = read_entries(entry)
    assert (read.year, read.missing) == (year, missing)


def test_long_documents_are_counted_in_full_but_shown_in_part():
    names = [f"N{chr(97 + i // 26 // 26)}{chr(97 + i // 26 % 26)}{chr(97 + i % 26)}" for i in range(700)]
    text = " ".join(f"({name}, 2020)" for name in names)
    result = check(f"{text}\n\nReferensi\n\n" + "\n".join(f"{name}, B. (2020). Judul. Penerbit." for name in names))
    assert result["totals"]["citations"] == result["totals"]["entries"] == 700
    assert result["totals"]["unmatched"] == result["totals"]["uncited"] == 0
    assert len(result["citations"]) == len(result["entries"]) == 500
