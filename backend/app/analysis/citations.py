"""Mencocokkan sitasi di dalam teks dengan daftar pustaka: gaya APA (nama, tahun) dan gaya nomor [1].

Semuanya dicocokkan dari tulisan pengguna sendiri. Tidak ada yang dicari ke internet, jadi modul ini tidak tahu
apakah sebuah rujukan benar-benar ada.
"""
import re
from collections import defaultdict
from difflib import get_close_matches
from itertools import islice
from typing import NamedTuple

from .bibliography import ROUND, Entry, plain, read_entries, years
from .text import references, words

MAX_NUMBER = 999
MAX_RANGE = 50
MAX_CITATIONS = 20_000
MAX_ROWS = 500

_SQUARE = re.compile(r"\[([\d\s,;–-]{1,60})\]")
_SPREAD = re.compile(r"\[(\d{1,3})\]\s?[–-]\s?\[(\d{1,3})\]")
_PERIOD = re.compile(r"\s*\d{4}\s?[–-]\s?\d{4}")
_SPLIT = re.compile(r",|&|\b(?:dan|and|dkk|et al)\b\.?")

LINKS = frozenset({"dan", "and", "&", "dkk.", "dkk", "et", "al.", "al"})
PARTICLES = frozenset({"al", "bin", "da", "de", "del", "den", "der", "di", "du", "el", "la", "le", "ter", "van", "von"})
# Kata berhuruf besar yang sering berada tepat sebelum tahun, tetapi bukan nama orang atau lembaga.
NOT_NAMES = frozenset("""
    bab bagian gambar grafik halaman lampiran persamaan tabel tahun figure table chapter
    januari februari maret april mei juni juli agustus september oktober november desember
    january february march may june july august october december
""".split())
OPENERS = NOT_NAMES | frozenset("""
    adapun berdasarkan berbeda dalam demikian hasil kajian karena ketika kemudian lalu lihat melalui menurut misalnya
    namun oleh pada penelitian seperti sebaliknya sedangkan sejalan selain selanjutnya sementara serta sesuai studi
    teori according although as both by for however in later like similarly study the while
""".split())


class Citation(NamedTuple):
    label: str
    names: tuple[str, ...]
    year: str
    number: int
    start: int


def _clean(raw: str) -> str:
    """Buang pengantar seperti "lihat" dari "lihat Santoso & Dewi". Kosong bila isinya bukan nama."""
    parts = raw.strip(" ,:*_").split()
    while parts and not parts[0][0].isupper() and parts[0] not in PARTICLES:
        parts.pop(0)
    if not parts or plain(parts[0]) in NOT_NAMES or any(c.isdigit() for part in parts for c in part):
        return ""
    return " ".join(parts)


def _names_before(text: str, end: int) -> str:
    """Rangkaian nama tepat sebelum "(2020)", misalnya "Santoso dan Dewi"."""
    taken: list[str] = []
    for token in reversed(text[max(0, end - 120):end].split()):
        bare = token.strip("*_(\"“")
        linked = LINKS.intersection(taken)
        if bare in LINKS or (taken and bare in PARTICLES):
            taken.append(bare)
        elif not bare[:1].isupper() or plain(bare) in OPENERS or bare[-1] in ".;:!?)" or (bare[-1] == "," and not linked):
            break
        else:
            taken.append(bare)
    while taken and taken[-1] in LINKS:
        taken.pop()
    return " ".join(reversed(taken))


def by_name(text: str) -> list[Citation]:
    found = []
    for group in ROUND.finditer(text):
        inside = group[1]
        dates = years(inside)
        if not dates or _PERIOD.match(inside):
            continue
        if inside[:dates[0].start].strip():
            pieces = [(part[:own[0].start], own) for part in inside.split(";") if (own := years(part))]
        else:
            pieces = [(_names_before(text, group.start()), dates)]
        for raw, own in pieces:
            label = _clean(raw)
            if names := tuple(filter(None, map(plain, _SPLIT.split(label)))):
                found += [Citation(f"{label}, {year.value}", names, year.value, 0, group.start()) for year in own]
    return found


def by_number(text: str) -> list[Citation]:
    # Pada "[2]–[5]", ujungnya sudah terbaca sendiri-sendiri. Yang ditambahkan hanya 3 dan 4.
    ranges = [(int(m[1]) + 1, int(m[2]) - 1, m.start()) for m in _SPREAD.finditer(text)]
    for group in _SQUARE.finditer(text):
        for part in re.split("[,;]", group[1]):
            ends = re.findall(r"\d+", part)
            if len(ends) in (1, 2):
                ranges.append((int(ends[0]), int(ends[-1]), group.start()))
    found = (
        Citation(f"[{n}]", (), "", n, start) for first, last, start in ranges if 0 < first <= MAX_NUMBER
        for n in range(first, min(last, first + MAX_RANGE) + 1)
    )
    return list(islice(found, MAX_CITATIONS))


class _Authors:
    """Mencari butir daftar pustaka menurut nama penulis pertama."""

    def __init__(self, entries: list[Entry]):
        self.entries = entries
        self.index: dict[str, list[int]] = defaultdict(list)
        self.guesses = 100
        for i, entry in enumerate(entries):
            if entry.names:
                # "Rizal Haris, M." juga dicari sebagai "Haris", dan "Badan Contoh Nasional" sebagai "BCN".
                parts = entry.names[0].split()
                for name in {entry.names[0], parts[-1], "".join(part[0] for part in parts)}:
                    self.index[name].append(i)

    def find(self, citation: Citation) -> tuple[list[int], str]:
        """Butir yang cocok, atau petunjuk bila tidak ada."""
        parts = citation.names[0].split()
        named = next((self.index[key] for i in range(len(parts)) if (key := " ".join(parts[i:])) in self.index), [])
        dated = [i for i in named if self.entries[i].year == citation.year]
        if not dated and citation.year[-1].isdigit():
            dated = [i for i in named if self.entries[i].year[:-1] == citation.year]
        if len(dated) > 1 and len(citation.names) > 1:
            dated = [i for i in dated if citation.names[1] in self.entries[i].names[1:]] or dated
        if dated:
            return dated, ""
        if named:
            other = ", ".join(sorted({self.entries[i].year or "tanpa tahun" for i in named})[:3])
            return [], f"Nama ini ada di daftar pustaka, tetapi tahunnya {other}."
        if self.guesses > 0:
            self.guesses -= 1
            near = get_close_matches(parts[-1][:40], [name[:40] for name in list(self.index)[:300]], 1, 0.8)
            if near:
                return [], f"Mungkin salah ketik. Di daftar pustaka ada “{near[0].title()}”."
        return [], "Tidak ada di daftar pustaka."


def _around(text: str, start: int) -> str:
    """Kata-kata di sekitar sitasi. Kata yang terpotong di kedua ujung dibuang."""
    before = text[max(0, start - 70):start].split()
    after = text[start:start + 60].split()
    return " ".join((before[1:] if start > 70 else before) + (after[:-1] if len(after) > 1 else after))


def _find_number(entries: list[Entry], citation: Citation) -> tuple[list[int], str]:
    same = [i for i, entry in enumerate(entries) if entry.number == citation.number]
    return same, "" if same else "Nomor ini tidak ada di daftar pustaka."


def check(text: str, style: str = "auto") -> dict:
    listed = references(text)
    entries, body = [], text
    if listed:
        title, content = listed
        entries = read_entries(text[content.start:content.end])
        body = text[:title.start] + " " * (content.end - title.start) + text[content.end:]
    named, numbered = by_name(body), by_number(body)
    if style == "auto":
        counts = (len(numbered), sum(entry.number > 0 for entry in entries))
        style = "number" if counts > (len(named), len(entries) // 2) else "apa"
    citations = sorted(numbered, key=lambda c: c.number) if style == "number" else named

    groups: dict[tuple, list[Citation]] = defaultdict(list)
    for citation in citations:
        groups[citation.names, citation.year, citation.number].append(citation)
    authors, used, rows = _Authors(entries), [0] * len(entries), []
    for same in groups.values():
        matches, note = _find_number(entries, same[0]) if style == "number" else authors.find(same[0])
        for i in matches:
            used[i] += len(same)
        if len(matches) > 1:
            note = f"Cocok dengan {len(matches)} rujukan. Bedakan, misalnya dengan huruf 2019a dan 2019b."
            if style == "number":
                note = "Nomor ini dipakai lebih dari satu rujukan."
        rows.append({
            "label": same[0].label[:120], "count": len(same), "around": _around(body, same[0].start), "note": note,
            "status": "missing" if not matches else "ambiguous" if len(matches) > 1 else "ok",
        })

    first_seen: dict[tuple, int] = {}
    listing = []
    for i, entry in enumerate(entries):
        same_as = first_seen.setdefault(tuple(word.key for word in words(entry.text)[entry.number > 0:][:12]), i)
        listing.append({
            "text": entry.text[:400], "cited": used[i], "missing": list(entry.missing),
            "same_as": same_as + 1 if same_as != i else None,
        })
    return {
        "style": style,
        "has_references": listed is not None,
        "citations": rows[:MAX_ROWS],
        "entries": listing[:MAX_ROWS],
        "totals": {
            "citations": len(citations),
            "unmatched": sum(row["status"] == "missing" for row in rows),
            "ambiguous": sum(row["status"] == "ambiguous" for row in rows),
            "entries": len(entries),
            "uncited": used.count(0),
            "incomplete": sum(bool(entry.missing) for entry in entries),
        },
    }
