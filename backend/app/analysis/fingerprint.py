"""Mencari potongan yang sama persis dengan sidik jari k-kata.

Pemilihan sidiknya memakai winnowing (Schleimer, Wilkerson, dan Aiken, 2003): dari setiap jendela berisi w sidik yang
berurutan, yang terkecil disimpan. Dua dokumen yang berbagi potongan sepanjang w + k - 1 kata pasti punya sidik yang
sama, padahal yang disimpan hanya sebagian kecil. Sidiknya dihitung bergulir seperti Karp dan Rabin (1987).
"""
from collections import defaultdict, deque
from hashlib import blake2b
from typing import NamedTuple

_PRIME = (1 << 61) - 1
_BASE = 1_000_003
# Kata yang diulang ribuan kali punya ribuan letak. Yang diperiksa cukup beberapa letak pertama.
MAX_PLACES = 16


class Passage(NamedTuple):
    a: int
    b: int
    length: int


def _hashes(keys: list[str], k: int) -> list[int]:
    numbers = {key: int.from_bytes(blake2b(key.encode(), digest_size=8).digest()) % _PRIME for key in set(keys)}
    drop, value, found = pow(_BASE, k, _PRIME), 0, []
    for i, key in enumerate(keys):
        value = value * _BASE + numbers[key]
        if i >= k:
            value -= numbers[keys[i - k]] * drop
        value %= _PRIME
        if i >= k - 1:
            found.append(value)
    return found


def _winnow(hashes: list[int], window: int) -> list[int]:
    """Letak sidik terkecil di tiap jendela, dengan antrean yang isinya selalu menaik."""
    chosen: list[int] = []
    queue: deque[int] = deque()
    for i, value in enumerate(hashes):
        while queue and hashes[queue[-1]] > value:
            queue.pop()
        queue.append(i)
        if queue[0] <= i - window:
            queue.popleft()
        if i >= window - 1 and (not chosen or chosen[-1] != queue[0]):
            chosen.append(queue[0])
    return chosen


def _extend(a: list[str], b: list[str], i: int, j: int, k: int, covered: bytearray, least: int) -> Passage | None:
    """Lebarkan kecocokan ke kiri dan kanan. Berhenti bila sudah lama melewati bagian yang sudah tercatat."""
    if a[i:i + k] != b[j:j + k]:
        return None
    left, known = 0, 0
    while i - left > 0 and j - left > 0 and a[i - left - 1] == b[j - left - 1] and known < least:
        left += 1
        known = known + 1 if covered[i - left] else 0
    right, known = k, 0
    while i + right < len(a) and j + right < len(b) and a[i + right] == b[j + right] and known < least:
        known = known + 1 if covered[i + right] else 0
        right += 1
    return Passage(i - left, j - left, left + right) if left + right >= least else None


def shared_passages(a: list[str], b: list[str], least: int) -> list[Passage]:
    """Potongan `a` sepanjang `least` kata atau lebih yang ada juga di `b`, urut menurut letaknya di `a`."""
    k = least // 2 + 1
    window = least - k + 1
    places: dict[int, list[int]] = defaultdict(list)
    hashes = _hashes(b, k)
    for j in _winnow(hashes, window):
        if len(places[hashes[j]]) < MAX_PLACES:
            places[hashes[j]].append(j)

    found: list[Passage] = []
    covered = bytearray(len(a))
    hashes = _hashes(a, k)
    for i in _winnow(hashes, window):
        around = slice(max(0, i - least), i + least)
        if hashes[i] not in places or 0 not in covered[around]:
            continue
        options = [_extend(a, b, i, j, k, covered, least) for j in places[hashes[i]]]
        for passage in sorted(filter(None, options), key=lambda p: -p.length):
            part = slice(passage.a, passage.a + passage.length)
            if 0 in covered[part]:
                covered[part] = b"\1" * passage.length
                found.append(passage)
    return sorted(found)
