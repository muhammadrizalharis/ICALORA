"""Membandingkan satu dokumen dengan beberapa dokumen lain. Cara hitungnya dijelaskan di docs/METODE.md."""
from .fingerprint import Passage, shared_passages
from .similarity import containment, cosine, shingles, tfidf, vocabulary
from .text import Span, Word, quotes, references, words

MAX_PASSAGES = 500


def _excluded(found: list[Word], spans: list[Span]) -> list[bool]:
    """Tandai kata yang berada di dalam salah satu bagian. Keduanya sudah urut, jadi cukup sekali jalan."""
    flags, i = [], 0
    for word in found:
        while i < len(spans) and spans[i].end <= word.start:
            i += 1
        flags.append(i < len(spans) and spans[i].start <= word.start)
    return flags


def _covered(passages: list[Passage], side: str, size: int) -> bytearray:
    flags = bytearray(size)
    for passage in passages:
        start = getattr(passage, side)
        flags[start:start + passage.length] = b"\1" * passage.length
    return flags


def _percent(part: int, whole: int) -> float:
    return round(100 * part / whole, 1) if whole else 0.0


def _in_letters(passage: Passage, a: list[Word], b: list[Word]) -> list[int]:
    """[awal A, akhir A, awal B, akhir B, jumlah kata], letaknya dihitung dalam huruf."""
    last = passage.length - 1
    return [a[passage.a].start, a[passage.a + last].end, b[passage.b].start, b[passage.b + last].end, passage.length]


def compare(texts: list[str], min_words: int = 8, skip_quotes: bool = True, skip_references: bool = True) -> dict:
    target = words(texts[0])
    quoted = _excluded(target, quotes(texts[0])) if skip_quotes else [False] * len(target)
    listed = references(texts[0]) if skip_references else None
    in_list = _excluded(target, [Span(listed[0].start, listed[1].end)] if listed else [])
    counted = [not (q or r) for q, r in zip(quoted, in_list)]
    # Kata yang dikecualikan diganti tanda yang tidak mungkin ada di dokumen lain, sehingga potongan terputus di sana.
    keys = [word.key if use else f"\0{i}" for i, (word, use) in enumerate(zip(target, counted))]
    used = [key for key in keys if key[0] != "\0"]
    pieces = {s for s in shingles(keys) if not any(key[0] == "\0" for key in s)}

    counts = [vocabulary(used)]
    anywhere = bytearray(len(target))
    pairs = []
    # Satu per satu, supaya yang ada di memori hanya dua dokumen walau pembandingnya banyak.
    for text in texts[1:]:
        other = words(text)
        their_keys = [word.key for word in other]
        counts.append(vocabulary(their_keys))
        passages = shared_passages(keys, their_keys, min_words)
        mine, theirs = _covered(passages, "a", len(target)), _covered(passages, "b", len(other))
        anywhere = bytearray(x | y for x, y in zip(anywhere, mine))
        shown = sorted(sorted(passages, key=lambda p: -p.length)[:MAX_PASSAGES])
        pairs.append({
            "words": len(other),
            "same_words": sum(mine),
            "percent": _percent(sum(mine), len(used)),
            "other_percent": _percent(sum(theirs), len(other)),
            "shingles": round(100 * containment(pieces, shingles(their_keys)), 1),
            "passage_count": len(passages),
            "passages": [_in_letters(passage, target, other) for passage in shown],
        })
    weights = tfidf(counts)
    for pair, vector in zip(pairs, weights[1:]):
        pair["vocabulary"] = round(100 * cosine(weights[0], vector), 1)
    return {
        "words": len(target),
        "counted_words": len(used),
        "quoted_words": sum(quoted),
        "reference_words": sum(r and not q for q, r in zip(quoted, in_list)),
        "same_words": sum(anywhere),
        "percent": _percent(sum(anywhere), len(used)),
        "pairs": pairs,
    }
