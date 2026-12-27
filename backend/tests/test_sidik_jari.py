import random

import pytest

from app.analysis.compare import compare
from app.analysis.fingerprint import MAX_PLACES, shared_passages


def covered(passages, side):
    return {getattr(p, side) + i for p in passages for i in range(p.length)}


def every_shared_word(a, b, least):
    """Jawaban yang pasti benar, dihitung dengan mencoba semua pasangan letak."""
    found = set()
    for i in range(len(a)):
        for j in range(len(b)):
            n = 0
            while i + n < len(a) and j + n < len(b) and a[i + n] == b[j + n]:
                n += 1
            if n >= least:
                found |= set(range(i, i + n))
    return found


@pytest.mark.parametrize("least", [5, 8, 13])
@pytest.mark.parametrize("seed", range(60))
def test_same_answer_as_trying_every_position(seed, least):
    rng = random.Random(seed)
    vocabulary = [f"k{i}" for i in range(rng.choice([4, 12, 60]))]
    b = rng.choices(vocabulary, k=rng.randint(10, 150))
    a = []
    while len(a) < 120:
        if rng.random() < 0.5:
            start = rng.randrange(len(b))
            a += b[start:start + rng.randint(1, 30)]
        else:
            a += rng.choices([*vocabulary, "baru"], k=rng.randint(1, 10))
    passages = shared_passages(a, b, least)
    assert all(a[p.a:p.a + p.length] == b[p.b:p.b + p.length] and p.length >= least for p in passages)
    assert covered(passages, "a") == every_shared_word(a, b, least)


def test_nothing_shorter_than_asked():
    shared = [f"s{i}" for i in range(7)]
    a, b = ["a1", *shared, "a2"], ["b1", "b2", *shared, "b3"]
    assert shared_passages(a, b, 8) == []
    assert shared_passages(a, b, 7) == [(1, 2, 7)]


def test_repeated_passage_is_found_every_time():
    piece = [f"s{i}" for i in range(10)]
    a = [*piece, "x", *piece, "y", *piece]
    assert covered(shared_passages(a, piece, 8), "a") == {*range(10), *range(11, 21), *range(22, 32)}


def test_many_repeats_stay_bounded():
    a = b = ["ya"] * 20_000
    passages = shared_passages(a, b, 8)
    assert len(passages) <= MAX_PLACES and covered(passages, "a") == set(range(20_000))


def sentence(prefix, count):
    return " ".join(f"{prefix}{i}" for i in range(count))


def test_empty_and_tiny_documents():
    assert compare(["", ""])["percent"] == 0
    assert compare(["satu dua", "satu dua"])["percent"] == 0
    assert compare(["...", "satu dua tiga"])["pairs"][0]["vocabulary"] == 0


def test_letters_marks_and_spacing_do_not_matter():
    a = "Literasi data adalah kemampuan membaca, mengolah, dan menafsirkan data."
    b = "LITERASI DATA\nadalah kemampuan membaca mengolah dan  menafsirkan data"
    result = compare([a, b])
    assert result["percent"] == result["pairs"][0]["other_percent"] == 100
    start, end, *_ = result["pairs"][0]["passages"][0]
    assert a[start:end] == a[:-1]


def test_several_documents_are_counted_once():
    first, second = sentence("a", 20), sentence("b", 20)
    result = compare([f"{first} {second} {sentence('c', 60)}", first, f"{first} {second}"])
    assert result["percent"] == 40
    assert [pair["percent"] for pair in result["pairs"]] == [20, 40]
    assert [pair["other_percent"] for pair in result["pairs"]] == [100, 100]


def test_quotes_and_references_can_be_left_out():
    source = sentence("s", 30)
    text = f"{sentence('a', 30)}\n\n“{source}” (Santoso, 2020)\n\nDaftar Pustaka\n\n{sentence('p', 20)}"
    left_out = compare([text, f"{source} {sentence('p', 20)}"])
    assert left_out["percent"] == 0
    assert (left_out["quoted_words"], left_out["reference_words"]) == (30, 22)
    assert left_out["counted_words"] == left_out["words"] - 52
    assert compare([text, source], skip_quotes=False)["same_words"] == 30
    assert compare([text, sentence("p", 20)], skip_references=False)["same_words"] == 20


def test_match_does_not_jump_over_a_quote():
    source = sentence("s", 12)
    assert compare([f'{sentence("s", 6)} "kutipan" s6 s7 s8 s9 s10 s11', source])["same_words"] == 0
