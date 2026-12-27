"""Analisis teks. Folder ini hanya memakai pustaka bawaan Python dan tidak menyentuh basis data."""
from .citations import check
from .compare import compare
from .style import measure


def analyse(kind: str, texts: list[str], options: dict) -> dict:
    if kind == "compare":
        return compare(texts, **options)
    if kind == "citations":
        return check(texts[0], **options)
    return measure(texts[0])
