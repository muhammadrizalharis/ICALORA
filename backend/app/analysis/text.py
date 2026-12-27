"""Memecah teks menjadi kata, kalimat, dan bagian yang dikecualikan.

Semua regex di sini tidak punya dua cara untuk mencocokkan huruf yang sama, jadi lamanya selalu sebanding
dengan panjang teks. tests/test_beban.py memeriksanya dengan teks yang sengaja dibuat berat.
"""
import re
import unicodedata
from typing import NamedTuple

WORD = re.compile(r"[^\W_]+(?:[-'’][^\W_]+)*")
_CHUNK = re.compile(r"\S+")
_QUOTE_MARK = re.compile(r'["“”„«»]|\n[ \t]*\n')
_CLOSING = {'"': '"', "“": "”", "„": "“”", "«": "»"}
# Tanda petik yang lupa ditutup tidak boleh membuat sisa dokumen dianggap kutipan.
MAX_QUOTE = 2000

ABBREVIATIONS = frozenset("""
    al bdk cf dkk dll dr dra drs dsb dst ed eds et fig gbr hal hj hlm ir jl kol mis no pp prof st tab vol vs
""".split())
REFERENCE_TITLES = frozenset({
    "bibliografi", "bibliography", "daftar pustaka", "daftar referensi", "daftar rujukan", "kepustakaan",
    "literature cited", "pustaka", "reference list", "references", "referensi", "rujukan", "works cited",
})
AFTER_REFERENCES = ("lampiran", "appendix", "appendices", "biodata", "riwayat hidup", "ucapan terima kasih")
_TITLE_NUMBER = re.compile(r"(?:bab\s+)?(?:\d{1,2}|[ivx]{1,5})[.)]?\s+")


class Word(NamedTuple):
    key: str
    start: int
    end: int


class Span(NamedTuple):
    start: int
    end: int


def words(text: str) -> list[Word]:
    keys: dict[str, str] = {}
    found = []
    for match in WORD.finditer(text):
        raw = match[0]
        if raw not in keys:
            keys[raw] = unicodedata.normalize("NFKC", raw).casefold().replace("’", "'")
        found.append(Word(keys[raw], match.start(), match.end()))
    return found


def _closes_sentence(chunk: str) -> bool:
    bare = chunk.rstrip("\"'”’)]»*_")
    if not bare.endswith((".", "!", "?", "…")):
        return False
    last = bare.rstrip(".").lstrip("(\"'“‘[").casefold()
    initial = len(last) == 1 and last.isalpha()
    return not bare.endswith(".") or not (initial or last in ABBREVIATIONS)


def sentences(text: str) -> list[Span]:
    """Kalimat berakhir pada . ! ? (kecuali singkatan), baris kosong, atau pergantian ke judul dan butir daftar."""
    found: list[Span] = []
    start = end = -1
    closed = heading = False
    for chunk in _CHUNK.finditer(text):
        if start >= 0:
            gap = text[end:chunk.start()]
            new_line = "\n" in gap and (heading or chunk[0][0] in "#-*>|")
            if gap.count("\n") > 1 or new_line or (closed and not chunk[0][0].islower()):
                found.append(Span(start, end))
                start = -1
        if start < 0:
            start, heading = chunk.start(), chunk[0][0] == "#"
        end, closed = chunk.end(), _closes_sentence(chunk[0])
    if start >= 0:
        found.append(Span(start, end))
    return [span for span in found if WORD.search(text, span.start, span.end)]


def lines(text: str) -> list[Span]:
    found, start = [], 0
    for line in text.split("\n"):
        found.append(Span(start, start + len(line)))
        start += len(line) + 1
    return found


def paragraphs(text: str) -> list[Span]:
    found: list[Span] = []
    open_since = -1
    for line in lines(text):
        if not text[line.start:line.end].strip():
            open_since = -1
        elif open_since < 0:
            open_since = line.start
            found.append(line)
        else:
            found[-1] = Span(open_since, line.end)
    return found


def quotes(text: str) -> list[Span]:
    """Bagian di antara tanda petik ganda dalam satu paragraf, dan baris kutipan Markdown (>)."""
    found = []
    opened = None
    for mark in _QUOTE_MARK.finditer(text):
        if mark[0][0] == "\n":
            opened = None
        elif opened is None:
            opened = mark if mark[0] in _CLOSING else None
        elif mark[0] in _CLOSING[opened[0]]:
            if mark.end() - opened.start() <= MAX_QUOTE:
                found.append(Span(opened.start(), mark.end()))
            opened = None
    found += [line for line in lines(text) if text[line.start:line.start + 1] == ">"]
    return sorted(found)


def _title(line: str) -> str:
    line = line.strip().strip("#*_ ").rstrip(":").casefold()
    return _TITLE_NUMBER.sub("", line, count=1) if len(line) <= 60 else ""


def references(text: str) -> tuple[Span, Span] | None:
    """Baris judul daftar pustaka dan isinya. Yang dipakai judul terakhir, karena daftar isi sering menyebutnya juga."""
    title, end = None, len(text)
    for line in lines(text):
        name = _title(text[line.start:min(line.end, line.start + 100)])
        if name in REFERENCE_TITLES:
            title, end = line, len(text)
        elif title and end == len(text) and name.startswith(AFTER_REFERENCES):
            end = line.start
    return (title, Span(min(title.end + 1, end), end)) if title else None
