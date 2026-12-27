"""Cetak tabel hasil, atau tulis langsung ke docs/METODE.md.

    PYTHONPATH=backend python -m evaluasi            mencetak
    PYTHONPATH=backend python -m evaluasi --tulis    memperbarui dokumen
"""
import re
import sys
from pathlib import Path

from . import salinan, sitasi

DOKUMEN = Path(__file__).resolve().parents[1] / "docs" / "METODE.md"
TABEL = {"salinan": salinan.tabel, "panjang": salinan.tabel_panjang, "sitasi": sitasi.tabel}


def perbarui(isi: str) -> str:
    """Ganti isi di antara tanda <!-- hasil:nama --> dan <!-- akhir -->."""
    for nama, buat in TABEL.items():
        pola = rf"(<!-- hasil:{nama} -->\n).*?(\n<!-- akhir -->)"
        isi = re.sub(pola, lambda m: m[1] + buat() + m[2], isi, flags=re.DOTALL)
    return isi


def main() -> None:
    if "--tulis" in sys.argv:
        DOKUMEN.write_text(perbarui(DOKUMEN.read_text(encoding="utf-8")), encoding="utf-8")
        return
    for nama, buat in TABEL.items():
        print(f"\n{nama}\n\n{buat()}")


if __name__ == "__main__":
    main()
