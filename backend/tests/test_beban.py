"""Teks yang sengaja dibuat berat. Lamanya harus sebanding dengan panjang teks, apa pun isinya."""
import itertools
import random
import time

import pytest

from app.analysis import analyse

LETTERS = 200_000


def filled(piece):
    return (piece * (LETTERS // len(piece) + 1))[:LETTERS]


def shuffled(piece_count, vocabulary):
    rng = random.Random(1)
    return filled(" ".join(rng.choices(vocabulary, k=piece_count)))


HEAVY = {
    "satu kata diulang": filled("ya "),
    "satu huruf tanpa jeda": filled("a"),
    "titik saja": filled("."),
    "titik berjarak": filled(". "),
    "baris kosong": filled("\n"),
    "baris berspasi": filled("\n" + " " * 500),
    "spasi saja": filled(" "),
    "kurung buka": filled("("),
    "kurung tanpa tutup": filled("(Santoso, 2020 " + "a" * 280),
    "kurung siku": filled("[1, "),
    "rentang besar": filled("[1-999] "),
    "sitasi berderet": filled("(A, 2020)"),
    "sitasi berbeda-beda": filled(" ".join(f"(Nama{a}{b}, 2020)" for a, b in itertools.product("abcdefgh", repeat=2))),
    "nama panjang sebelum tahun": filled("Santoso dan " * 30 + "(2020) "),
    "tanda petik": filled('"'),
    "petik berselang": filled('"a '),
    "petik pembuka": filled("“"),
    "tanda hubung": filled("a-"),
    "garis bawah": filled("_"),
    "judul daftar pustaka": filled("Daftar Pustaka\n"),
    "daftar pustaka panjang": "Daftar Pustaka\n" + filled("Santoso, B. (2020). A.\n"),
    "butir satu huruf": "(Santoso, 2020)\nDaftar Pustaka\n" + filled("A, b.\n\n"),
    "daftar bernomor": "[1]\nReferensi\n" + filled("[1] A. B, \"C,\" 2020.\n"),
    "petik di daftar bernomor": "[1]\nReferensi\n" + filled("[1] " + "“" * 2990 + "\n"),
    "tahun berderet": "Daftar Pustaka\n" + filled("2020 "),
    "inisial berderet": "Daftar Pustaka\n" + filled("A. "),
    "dua kata bergantian": shuffled(50_000, ["a", "b"]),
    "berulang tiap seratus": filled("a " * 100 + "b "),
}


@pytest.mark.parametrize("name", HEAVY)
def test_heavy_text_stays_fast(name):
    started = time.perf_counter()
    analyse("compare", [HEAVY[name]] * 4, {"min_words": 5})
    analyse("citations", [HEAVY[name]], {})
    analyse("style", [HEAVY[name]], {})
    assert time.perf_counter() - started < 6


@pytest.mark.parametrize("a,b", list(itertools.permutations(
    ["satu kata diulang", "dua kata bergantian", "berulang tiap seratus"], 2)))
def test_heavy_pairs_stay_fast(a, b):
    started = time.perf_counter()
    analyse("compare", [HEAVY[a], HEAVY[b]], {"min_words": 5})
    assert time.perf_counter() - started < 6
