import pytest

from app.analysis.text import paragraphs, quotes, references, sentences, words


def cut(text, spans):
    return [text[span.start:span.end] for span in spans]


def test_words_ignore_marks_case_and_width():
    assert [w.key for w in words("Anak-anak _Membaca_ (buku), Jum'at ﬁlm 2024!")] == [
        "anak-anak", "membaca", "buku", "jum'at", "film", "2024"]


@pytest.mark.parametrize("text,expected", [
    ("Satu dua. Tiga empat! Lima?", ["Satu dua.", "Tiga empat!", "Lima?"]),
    ("Menurut Prof. Dr. B. Santoso dkk. hasilnya baik. Selesai.",
     ["Menurut Prof. Dr. B. Santoso dkk. hasilnya baik.", "Selesai."]),
    ("Nilainya 3.5 poin. naik", ["Nilainya 3.5 poin. naik"]),
    ("“Benar.” Lalu pulang.", ["“Benar.”", "Lalu pulang."]),
    ("# Judul\nIsi pertama\nmasih sama.\n\nParagraf baru", ["# Judul", "Isi pertama\nmasih sama.", "Paragraf baru"]),
    ("Daftar:\n- satu\n- dua", ["Daftar:", "- satu", "- dua"]),
    ("... !!! ---", []),
])
def test_sentences(text, expected):
    assert cut(text, sentences(text)) == expected


def test_paragraphs():
    text = "\n\nSatu\ndua\n  \nTiga\n"
    assert cut(text, paragraphs(text)) == ["Satu\ndua", "Tiga"]


@pytest.mark.parametrize("text,expected", [
    ('Ia berkata "saya setuju" lalu pergi.', ['"saya setuju"']),
    ("“satu” dan „dua“ dan «tiga»", ["“satu”", "„dua“", "«tiga»"]),
    ('Lupa "menutup kutipan.\n\nParagraf "berikutnya" aman.', ['"berikutnya"']),
    ("> kutipan blok\nbukan kutipan", ["> kutipan blok"]),
    ("“" + "a" * 3000 + "”", []),
])
def test_quotes(text, expected):
    assert cut(text, quotes(text)) == expected


@pytest.mark.parametrize("title", ["Daftar Pustaka", "## DAFTAR PUSTAKA", "**Referensi:**", "BAB VI DAFTAR PUSTAKA",
                                   "6. References", "Works Cited"])
def test_reference_list_is_found(title):
    text = f"Isi tulisan.\n\n{title}\nSantoso, B. (2020).\n\nLampiran A\nTabel"
    _, body = references(text)
    assert text[body.start:body.end].strip() == "Santoso, B. (2020)."


def test_last_title_wins_and_sentences_are_not_titles():
    text = "Daftar isi\nDaftar Pustaka\n\nPada daftar pustaka ini ada kesalahan.\n\nDaftar Pustaka\nButir"
    assert text[slice(*references(text)[1])] == "Butir"
    assert references("Lihat daftar pustaka di bawah ini.") is None
