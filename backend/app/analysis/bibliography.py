"""Membaca daftar pustaka: memisahkan butirnya, lalu mencari nama, tahun, dan bagian yang belum ditulis."""
import re
from typing import NamedTuple

from .text import WORD, lines

NO_DATE = "t.t."
MAX_ENTRIES = 1000

ROUND = re.compile(r"\(([^()]{1,300})\)")
_YEAR = re.compile(r"(?<![\w/.])((?:1[5-9]|20)\d\d|n\.d\.|t\.t\.)([a-z]?)(?!\w)", re.IGNORECASE)
_NUMBER = re.compile(r"\[?(\d{1,3})[\].)]\s+")
_FIRST_AUTHOR = re.compile(r"[^\W\d_][\w'’ -]{0,60},\s[^\W\d_]\.")
_SECOND_AUTHOR = re.compile(r"(?:&|\bdan\b|\band\b)\s*([^\W\d_][\w'’ -]{0,60}),")
_TRAILING_AUTHOR = re.compile(r"(?:&|\bdan|\band)\s+\w$")


class Year(NamedTuple):
    value: str
    start: int
    end: int


class Entry(NamedTuple):
    text: str
    number: int
    names: tuple[str, ...]
    year: str
    missing: tuple[str, ...]


def years(text: str) -> list[Year]:
    return [
        Year(NO_DATE if m[1][0] in "nNtT" else m[1] + m[2].casefold(), m.start(), m.end()) for m in _YEAR.finditer(text)
    ]


def plain(name: str) -> str:
    return " ".join(name.replace("’", "'").casefold().split()).strip(" .,:*_\"“”")


def _is_title(part: str) -> bool:
    """Paling sedikit dua kata selain inisial, dan bukan "Raharjo dan D"."""
    return sum(len(w) > 2 or w.islower() for w in WORD.findall(part)) > 1 and not _TRAILING_AUTHOR.search(part)


def _split_dated(text: str, numbered: bool) -> tuple[str, str] | None:
    """Pisahkan "Santoso, B. (2020). Judul. Penerbit." di tahunnya. None bila tahunnya ditulis di belakang."""
    for group in ROUND.finditer(text[:600]):
        if years(group[1]) and '"' not in text[:group.start()] and "“" not in text[:group.start()]:
            return text[:group.start()], text[group.end():]
    first = next(iter(years(text[:600])), None)
    if first and not numbered and WORD.search(text, first.end):
        return text[:first.start], text[first.end:]
    return None


def read_entry(text: str) -> Entry:
    number, full = 0, text
    if match := _NUMBER.match(text):
        number, text = int(match[1]), text[match.end():]
    text = text[:3000]
    dated = _split_dated(text, number > 0)
    if dated:
        authors, rest = dated
        parts = [part for part in re.split(r"[.?!]\s", rest.strip(" .,:")) if WORD.search(part)]
        year = years(text[len(authors):])[0].value
        has_title, has_source = len(parts) > 0, len(parts) > 1
    else:
        year = next((year.value for year in reversed(years(text))), "")
        quoted = re.search(r'["“][^"“”]{3,}["”]', text)
        authors = text[:quoted.start()] if quoted else text.partition(".")[0]
        parts = re.split(r"[.,?!:]\s", text[quoted.end():] if quoted else text)
        titles = [i for i, part in enumerate(parts) if _is_title(part)]
        has_title = bool(quoted or titles)
        after = parts if quoted else parts[titles[0] + 1:] if titles else []
        has_source = any(len(w) > 2 and w.isalpha() for part in after for w in WORD.findall(part))
    present = {"penulis": any(c.isalpha() for c in authors), "tahun": year, "judul": has_title, "sumber": has_source}
    second = _SECOND_AUTHOR.search(authors[:600])
    names = (plain(authors.split(",")[0][:100]), plain(second[1]) if second else "")
    return Entry(full, number, tuple(filter(None, names)), year, tuple(name for name, found in present.items() if not found))


def read_entries(text: str) -> list[Entry]:
    """Pisahkan daftar menjadi butir. Baris lanjutan digabungkan ke butir di atasnya."""
    rows = [text[line.start:line.end].strip().lstrip("-*• ") for line in lines(text)]
    filled = [row for row in rows if row]
    numbered = 2 * sum(bool(_NUMBER.match(row)) for row in filled) > len(filled)
    blocks: list[list[str]] = []
    after_gap = True
    for row in rows:
        if not row:
            after_gap = True
            continue
        if numbered:
            starts = bool(_NUMBER.match(row))
        else:
            starts = after_gap or bool(_FIRST_AUTHOR.match(row) or any(years(g[1]) for g in ROUND.finditer(row[:200])))
        if starts or not blocks:
            blocks.append([row])
        else:
            blocks[-1].append(row)
        after_gap = False
    joined = (" ".join(block) for block in blocks[:MAX_ENTRIES])
    return [read_entry(block) for block in joined if WORD.search(block)]
