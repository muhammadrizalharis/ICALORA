"""Seberapa tepat potongan salinan ditemukan setelah teksnya diubah dengan cara tertentu."""
import random
from collections.abc import Callable
from statistics import mean
from typing import NamedTuple

from app.analysis.compare import compare
from app.analysis.text import words

from .bahan import PENGGANTI, kalimat, paragraf

SENDIRI, DISALIN = 36, 24
Kalimat = list[list[str]]


def ganti(kalimat_asal: Kalimat, acak: random.Random, bagian: float) -> Kalimat:
    return [[acak.choice(PENGGANTI) if acak.random() < bagian else kata for kata in k] for k in kalimat_asal]


def sisip(kalimat_asal: Kalimat, acak: random.Random) -> Kalimat:
    """Satu kata baru di sekitar tengah tiap kalimat."""
    return [k[:(n := len(k) // 2 + acak.randint(-2, 2))] + [acak.choice(PENGGANTI)] + k[n:] for k in kalimat_asal]


def tukar(kalimat_asal: Kalimat, acak: random.Random) -> Kalimat:
    return acak.sample(kalimat_asal, len(kalimat_asal))


def tulis_ulang(kalimat_asal: Kalimat, acak: random.Random) -> Kalimat:
    """Lebih dari separuh kata diganti dan paruh kalimatnya dibalik. Pengganti kasar untuk parafrase."""
    return [k[len(k) // 2:] + k[:len(k) // 2] for k in ganti(kalimat_asal, acak, 0.6)]


PERLAKUAN: dict[str, Callable[[Kalimat, random.Random], Kalimat] | None] = {
    "tanpa salinan": None,
    "disalin persis": lambda k, acak: k,
    "urutan kalimat ditukar": tukar,
    "disisipi satu kata per kalimat": sisip,
    "1 dari 10 kata diganti": lambda k, acak: ganti(k, acak, 0.1),
    "3 dari 10 kata diganti": lambda k, acak: ganti(k, acak, 0.3),
    "ditulis ulang": tulis_ulang,
}


class Kasus(NamedTuple):
    diperiksa: str
    sumber: str
    dari_sumber: list[bool]


class Nilai(NamedTuple):
    dari_sumber: float
    dilaporkan: float
    tertangkap: float | None
    tepat: float | None
    tiga_kata: float
    kosakata: float


def buat(perlakuan: str, benih: int) -> Kasus:
    """Dokumen buatan: 36 kalimat sendiri, lalu 24 kalimat dari sumber disisipkan di tengahnya."""
    acak = random.Random(f"{perlakuan}/{benih}")
    sumber = [kalimat(acak) for _ in range(SENDIRI + DISALIN)]
    sendiri = [kalimat(acak) for _ in range(SENDIRI)]
    ubah = PERLAKUAN[perlakuan]
    awal = acak.randrange(SENDIRI)
    salinan = ubah(sumber[awal:awal + DISALIN], acak) if ubah else []
    letak = acak.randrange(SENDIRI)
    susunan = [(k, False) for k in sendiri[:letak]] + [(k, True) for k in salinan] + [(k, False) for k in sendiri[letak:]]
    label = [asal for k, asal in susunan for _ in words(" ".join(k))]
    return Kasus(paragraf([k for k, _ in susunan]), paragraf(sumber), label)


def nilai(kasus: Kasus, min_words: int) -> Nilai:
    hasil = compare([kasus.diperiksa, kasus.sumber], min_words)
    pasangan = hasil["pairs"][0]
    ditandai = [
        any(awal <= kata.start < akhir for awal, akhir, *_ in pasangan["passages"]) for kata in words(kasus.diperiksa)
    ]
    benar = sum(d and s for d, s in zip(ditandai, kasus.dari_sumber))
    return Nilai(
        100 * mean(kasus.dari_sumber), hasil["percent"],
        100 * benar / sum(kasus.dari_sumber) if any(kasus.dari_sumber) else None,
        100 * benar / sum(ditandai) if any(ditandai) else None,
        pasangan["shingles"], pasangan["vocabulary"],
    )


def rata(perlakuan: str, ulang: int, min_words: int = 8) -> Nilai:
    semua = [nilai(buat(perlakuan, benih), min_words) for benih in range(ulang)]
    kolom = ([n for n in isi if n is not None] for isi in zip(*semua))
    return Nilai(*(mean(isi) if isi else None for isi in kolom))


def _persen(angka: float | None) -> str:
    return "–" if angka is None else f"{angka:.0f}%"


def tabel(ulang: int = 20) -> str:
    baris = ["| Perlakuan | Dari sumber | Dilaporkan | Tertangkap | Tepat | Tiga kata | Kosakata |",
             "|---|---|---|---|---|---|---|"]
    baris += [f"| {p} | {' | '.join(map(_persen, rata(p, ulang)))} |" for p in PERLAKUAN]
    return "\n".join(baris)


def tabel_panjang(ulang: int = 20) -> str:
    """Pengaruh panjang potongan terpendek terhadap yang tertangkap dan yang salah tandai."""
    baris = ["| Potongan terpendek | Tanpa salinan, dilaporkan | 1 dari 10 kata diganti, tertangkap | Tepat |",
             "|---|---|---|---|"]
    for kata in (5, 8, 12, 20):
        kosong, diganti = rata("tanpa salinan", ulang, kata), rata("1 dari 10 kata diganti", ulang, kata)
        baris.append(f"| {kata} kata | {kosong.dilaporkan:.1f}% | {_persen(diganti.tertangkap)} | {_persen(diganti.tepat)} |"
                     .replace(".", ","))
    return "\n".join(baris)
