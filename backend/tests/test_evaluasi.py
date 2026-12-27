from pathlib import Path

import pytest
from evaluasi import salinan, sitasi
from evaluasi.__main__ import DOKUMEN, perbarui

from app.analysis.text import words


@pytest.mark.parametrize("treatment", salinan.PERLAKUAN)
def test_answers_match_the_generated_text(treatment):
    case = salinan.buat(treatment, 3)
    assert len(case.dari_sumber) == len(words(case.diperiksa))
    assert any(case.dari_sumber) == (treatment != "tanpa salinan")
    assert case == salinan.buat(treatment, 3)


def test_what_the_method_promises():
    """Yang dijanjikan di docs/METODE.md, diperiksa lewat angka dan bukan hanya lewat tabelnya."""
    exact, moved, rewritten = (
        salinan.rata(name, 10) for name in ("disalin persis", "urutan kalimat ditukar", "ditulis ulang"))
    assert exact.tertangkap > 99 and exact.tepat > 95
    assert moved.tertangkap > 95
    assert rewritten.tertangkap < 1
    assert salinan.rata("tanpa salinan", 10).dilaporkan < 1


def test_planted_citation_mistakes_have_answers():
    text, answers = sitasi.buat("apa", 1)
    assert "Daftar Pustaka" in text
    assert [len(found) for found in answers.values()] == [3, 3, 3]


def test_tables_in_the_docs_are_current():
    text = Path(DOKUMEN).read_text(encoding="utf-8")
    assert text.count("<!-- hasil:") == 3
    assert perbarui(text) == text
