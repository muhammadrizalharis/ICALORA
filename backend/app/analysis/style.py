"""Statistik gaya tulis dan keterbacaan. Hanya menghitung, tidak menebak siapa atau apa yang menulis."""
from collections import Counter
from statistics import mean, median, pstdev

from .stopwords import STOPWORDS
from .text import paragraphs, references, sentences, words

MATTR_WINDOW = 50
LONG_WORD = 7
LENGTH_GROUPS = ((1, 10), (11, 20), (21, 30), (31, 40), (41, None))
MAX_SHOWN = 300


def _mattr(keys: list[str]) -> float:
    """Rata-rata keragaman kata di tiap jendela 50 kata (Covington dan McFall, 2010), supaya tidak bergantung panjang."""
    if len(keys) <= MATTR_WINDOW:
        return len(set(keys)) / len(keys)
    inside = Counter(keys[:MATTR_WINDOW])
    total = len(inside)
    for old, new in zip(keys, keys[MATTR_WINDOW:]):
        inside[new] += 1
        inside[old] -= 1
        if not inside[old]:
            del inside[old]
        total += len(inside)
    return total / (len(keys) - MATTR_WINDOW + 1) / MATTR_WINDOW


def _phrases(keys: list[str]) -> list[list]:
    """Rangkaian tiga kata yang berulang, asal tidak seluruhnya kata umum."""
    counts = Counter(zip(keys, keys[1:], keys[2:]))
    often = [(phrase, n) for phrase, n in counts.most_common(200) if n >= 3 and not STOPWORDS.issuperset(phrase)]
    return [[" ".join(phrase), n] for phrase, n in often[:10]]


def _shorten(text: str) -> str:
    text = " ".join(text[:MAX_SHOWN + 1].split())
    return text[:MAX_SHOWN - 1] + "…" if len(text) >= MAX_SHOWN else text


def measure(text: str) -> dict:
    if listed := references(text):
        text = text[:listed[0].start] + text[listed[1].end:]
    found = words(text)
    keys = [word.key for word in found]
    if not keys:
        return {"words": 0}
    spans, lengths, i = sentences(text), [], 0
    for span in spans:
        first = i
        while i < len(found) and found[i].start < span.end:
            i += 1
        lengths.append(i - first)
    counts = Counter(keys)
    long_share = sum(len(key) >= LONG_WORD for key in keys) / len(keys)
    longest = sorted(range(len(spans)), key=lambda n: -lengths[n])[:5]
    return {
        "words": len(keys),
        "sentences": len(spans),
        "paragraphs": len(paragraphs(text)),
        "minutes": round(len(keys) / 200, 1),
        "sentence_mean": round(mean(lengths), 1),
        "sentence_median": median(lengths),
        "sentence_spread": round(pstdev(lengths), 1),
        "sentence_groups": [
            [f"{low}–{high}" if high else f"≥ {low}", sum(low <= n and (high is None or n <= high) for n in lengths)]
            for low, high in LENGTH_GROUPS
        ],
        "longest_sentences": [[lengths[n], _shorten(text[spans[n].start:spans[n].end])] for n in longest],
        "word_length": round(mean(map(len, keys)), 1),
        "long_words": round(100 * long_share, 1),
        "different_words": len(counts),
        "variety": round(_mattr(keys), 2),
        "once": round(100 * sum(n == 1 for n in counts.values()) / len(counts), 1),
        "lix": round(len(keys) / len(spans) + 100 * long_share, 1),
        "top_words": [
            [key[:40], n] for key, n in counts.most_common() if n > 1 and len(key) > 2 and key not in STOPWORDS
        ][:12],
        "phrases": _phrases(keys),
    }
