"""Seberapa tepat pemeriksa sitasi menemukan kesalahan yang sengaja ditanam."""
import random
from typing import NamedTuple

from app.analysis.citations import check

from .bahan import kalimat

NAMA = """Santoso Rahmawati Pratama Lestari Hidayat Wijaya Kusuma Nugroho Permata Saputra Anggraini Setiawan
Maharani Firmansyah Puspita Ramadhan Utami Gunawan Safitri Hakim Wulandari Prasetyo Amelia Kurniawan""".split()
LEMBAGA = ["Badan Contoh Nasional", "Lembaga Uji Karangan", "van der Berg", "Al-Farisi", "O'Brien"]
JUMLAH = 20
MASALAH = ("tanpa pasangan", "tidak disitasi", "tidak lengkap")


class Dokumen(NamedTuple):
    teks: str
    jawaban: dict[str, set[str]]


def _butir(gaya: str, i: int, nama: list[str], tahun: int, judul: str, lengkap: bool) -> str:
    sumber = f" Jurnal Karangan, {i + 1}(2), 10–{20 + i}." if lengkap else ""
    if gaya == "apa":
        penulis = ", & ".join(f"{n}, {n[0]}." if " " not in n or n[0].islower() else f"{n}." for n in nama)
        return f"{penulis} ({tahun}). {judul}.{sumber}"
    penulis = " dan ".join(f"{n[0]}. {n}" for n in nama)
    return f'[{i + 1}] {penulis}, "{judul},"{sumber.rstrip(".") + "," if lengkap else ""} {tahun}.'


def _singkatan(nama: str) -> str:
    return "".join(kata[0] for kata in nama.split())


def _sitasi(gaya: str, acak: random.Random, i: int, nama: list[str], tahun: int) -> str:
    isi = " ".join(kalimat(acak))
    if gaya == "nomor":
        return f"{isi} [{i + 1}]."
    if nama[0].startswith(("Badan", "Lembaga")) and acak.random() < 0.5:
        return f"{isi} ({_singkatan(nama[0])}, {tahun})."
    berdua = len(nama) > 1
    bentuk = acak.randrange(4)
    if bentuk == 0:
        return f"Menurut {' dan '.join(nama)} ({tahun}), {isi.lower()}."
    if bentuk == 1:
        return f"{isi} (lihat {' & '.join(nama)}, {tahun}, hlm. {i + 3})."
    if bentuk == 2 and not berdua and " " not in nama[0]:
        return f"{isi}. {nama[0]} dkk. ({tahun}) sependapat."
    return f"{isi} ({' & '.join(nama)}, {tahun})."


def buat(gaya: str, benih: int) -> Dokumen:
    """Dua puluh rujukan. Tiga tidak masuk daftar, tiga tidak pernah disitasi, dan tiga tidak punya sumber.

    Ada juga yang memang sulit: lembaga yang disingkat, tempat dan tahun dalam kurung, dan judul yang memuat titik.
    """
    acak = random.Random(f"{gaya}/{benih}")
    penulis = [[n] for n in acak.sample(NAMA + LEMBAGA, JUMLAH)]
    for nama in acak.sample(penulis, 6):
        nama.append(acak.choice([n for n in NAMA if n not in nama]))
    urutan = acak.sample(range(JUMLAH), 9)
    hilang, diam, kurang = set(urutan[:3]), set(urutan[3:6]), set(urutan[6:])
    kalimat_teks, daftar = [], []
    jawaban: dict[str, set[str]] = {masalah: set() for masalah in MASALAH}
    for i, nama in enumerate(penulis):
        tahun, judul = acak.randint(2001, 2024), " ".join(kalimat(acak)[2:8]).capitalize()
        if acak.random() < 0.2:
            judul += ". Bagian kedua"
        butir = _butir(gaya, i, nama, tahun, judul, i not in kurang)
        if i not in diam:
            kalimat_teks.append(_sitasi(gaya, acak, i, nama, tahun))
        if i not in hilang:
            daftar.append(butir)
        for masalah, isi in zip(MASALAH, (hilang, diam, kurang)):
            if i in isi:
                tanda = f"[{i + 1}]" if gaya == "nomor" else nama[0]
                jawaban[masalah].add(tanda if isi is hilang else butir)
    kalimat_teks.append(f"{' '.join(kalimat(acak))} (Makassar, {acak.randint(2001, 2024)}).")
    acak.shuffle(kalimat_teks)
    return Dokumen("\n\n".join([*kalimat_teks, "Daftar Pustaka", *daftar]), jawaban)


def temuan(teks: str) -> dict[str, set[str]]:
    hasil = check(teks)
    return {
        "tanpa pasangan": {c["label"] for c in hasil["citations"] if c["status"] == "missing"},
        "tidak disitasi": {e["text"] for e in hasil["entries"] if not e["cited"]},
        "tidak lengkap": {e["text"] for e in hasil["entries"] if e["missing"]},
    }


def _cocok(jawaban: str, ditemukan: str) -> bool:
    """Sitasi "BCN, 2020" juga benar untuk lembaga "Badan Contoh Nasional"."""
    return ditemukan.startswith((jawaban, f"{_singkatan(jawaban)},"))


def ukur(gaya: str, ulang: int) -> dict[str, tuple[int, int, int]]:
    """Untuk tiap masalah: jumlah yang ditanam, yang ditemukan dengan benar, dan yang salah lapor."""
    hitung = {masalah: [0, 0, 0] for masalah in MASALAH}
    for benih in range(ulang):
        dokumen = buat(gaya, benih)
        for masalah, ditemukan in temuan(dokumen.teks).items():
            ditanam = dokumen.jawaban[masalah]
            benar = sum(any(_cocok(j, d) for d in ditemukan) for j in ditanam)
            salah = sum(not any(_cocok(j, d) for j in ditanam) for d in ditemukan)
            hitung[masalah] = [a + b for a, b in zip(hitung[masalah], (len(ditanam), benar, salah))]
    return {masalah: tuple(isi) for masalah, isi in hitung.items()}


def tabel(ulang: int = 20) -> str:
    baris = ["| Gaya | Masalah | Ditanam | Ditemukan | Salah lapor |", "|---|---|---|---|---|"]
    for gaya, nama in (("apa", "APA"), ("nomor", "Nomor")):
        for masalah, isi in ukur(gaya, ulang).items():
            baris.append(f"| {nama} | {masalah} | {' | '.join(map(str, isi))} |")
    return "\n".join(baris)
