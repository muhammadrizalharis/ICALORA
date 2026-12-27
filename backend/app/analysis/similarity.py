"""Kemiripan umum: bagian rangkaian tiga kata yang sama (Broder, 1997) dan TF-IDF (Salton dan Buckley, 1988)."""
import math
from collections import Counter

from .stopwords import STOPWORDS

SHINGLE = 3


def shingles(keys: list[str]) -> set[tuple[str, ...]]:
    return set(zip(*(keys[i:] for i in range(SHINGLE))))


def containment(a: set, b: set) -> float:
    """Bagian isi `a` yang juga ada di `b`, 0 sampai 1. Tidak setangkup: potongan pendek bisa termuat penuh."""
    return len(a & b) / len(a) if a else 0.0


def vocabulary(keys: list[str]) -> Counter:
    """Jumlah tiap kata, tanpa kata umum seperti "yang"."""
    return Counter(key for key in keys if key not in STOPWORDS)


def tfidf(counts: list[Counter]) -> list[dict[str, float]]:
    """Bobot tiap kata dari jumlah kemunculannya, dengan panjang vektor 1."""
    spread = Counter(key for count in counts for key in count)
    vectors = []
    for count in counts:
        weights = {
            key: (1 + math.log(n)) * (1 + math.log((1 + len(counts)) / (1 + spread[key]))) for key, n in count.items()
        }
        size = math.sqrt(math.fsum(w * w for w in weights.values())) or 1.0
        vectors.append({key: w / size for key, w in weights.items()})
    return vectors


def cosine(a: dict[str, float], b: dict[str, float]) -> float:
    return math.fsum(weight * b[key] for key, weight in a.items() if key in b)
