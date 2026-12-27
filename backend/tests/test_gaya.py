import pytest

from app.analysis.style import measure


def test_small_example_by_hand():
    result = measure("Saya membaca buku. Buku itu menjelaskan pengukuran sederhana.\n\nSelesai.")
    assert (result["words"], result["sentences"], result["paragraphs"]) == (9, 3, 2)
    assert (result["sentence_mean"], result["sentence_median"]) == (3, 3)
    # LIX: 9 kata / 3 kalimat + 100 × 5 kata panjang / 9 kata
    assert result["lix"] == 58.6
    assert result["different_words"] == 8 and result["variety"] == round(8 / 9, 2)
    assert result["top_words"][0] == ["buku", 2]


def test_variety_does_not_depend_on_length():
    words = [f"kata{i}" for i in range(100)]
    short, long = (measure(" ".join(words * n))["variety"] for n in (1, 20))
    assert short == long == 1


def test_repeated_phrases_skip_common_words():
    result = measure("hasil uji coba dan yang di. " * 4)
    phrases = dict(map(tuple, result["phrases"]))
    assert phrases["hasil uji coba"] == 4
    assert "dan yang di" not in phrases


def test_sentence_groups_cover_every_sentence():
    text = " ".join("kata " * n + "akhir." for n in (3, 15, 25, 35, 60))
    result = measure(text.title())
    assert [count for _, count in result["sentence_groups"]] == [1, 1, 1, 1, 1]
    assert result["longest_sentences"][0][0] == 61


@pytest.mark.parametrize("text", ["", "... !!!", "Daftar Pustaka\nSantoso, B. (2020)."])
def test_nothing_to_measure(text):
    assert measure(text) == {"words": 0}
