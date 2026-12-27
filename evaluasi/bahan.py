"""Menyusun kalimat bahasa Indonesia dari potongan acak. Isinya karangan dan tidak menyatakan fakta apa pun."""
import random


def _daftar(teks: str) -> list[str]:
    return [potongan.strip() for potongan in teks.replace("\n", " ").split("|")]


PEMBUKA = _daftar("""pada semester pertama|di wilayah pesisir|selama masa pengamatan|dalam kelompok kecil|setelah pelatihan|
menjelang akhir tahun|berdasarkan catatan lapangan|sebelum kegiatan dimulai|di kelas yang ramai|pada tahap awal|
selama tiga bulan|dalam diskusi terbuka|setelah wawancara|di sekolah menengah|pada pertemuan kedua|di ruang praktik|
menurut catatan pengelola|dalam suasana santai|pada hari kerja|selama musim hujan""")
PELAKU = _daftar("""mahasiswa|responden|guru|peneliti|warga|nelayan|pustakawan|pengembang|petugas|peserta|orang tua siswa|
pengurus koperasi|dosen|relawan|pemilik usaha|kader kesehatan|petani|siswa|pendamping|pengelola""")
SIFAT_ORANG = _daftar("muda|setempat|berpengalaman|terpilih|baru|senior|dari dua desa|yang hadir|yang bersedia|lainnya")
KERJA = _daftar("""membandingkan|mencatat|menyusun|mempertanyakan|memeriksa|menjelaskan|mengembangkan|mendiskusikan|
menyederhanakan|mengukur|merapikan|mengamati|menguji|memetakan|menafsirkan|menyebarkan|meringkas|memperbaiki|
mengelompokkan|meninjau""")
BENDA = _daftar("""hasil pengukuran|catatan belajar|kebiasaan membaca|data curah hujan|laporan keuangan|jadwal kegiatan|
kualitas air|sumber bacaan|peta jalur|cara merawat alat|pola tanam|kuesioner|arsip foto|rencana anggaran|modul pelatihan|
harga ikan|daftar istilah|contoh soal|panduan keselamatan|rekaman diskusi""")
SIFAT_BENDA = _daftar("""harian|mandiri|digital|sederhana|bersama|tahunan|dasar|lama|penting|bulanan|tertulis|terbuka|
yang belum lengkap|yang paling sering dipakai|dari tiga lokasi|milik kelompok lain|untuk pemula|di tingkat desa|
yang disimpan di lemari|hasil sumbangan""")
CARA = _daftar("""dengan lembar isian|tanpa bimbingan khusus|secara bergantian|melalui aplikasi|dengan ukuran seragam|
bersama tim lain|dalam waktu singkat|memakai alat seadanya|dengan teliti|lewat papan tulis|secara berkala|
sesuai pedoman|dengan bahasa sehari-hari|melalui kunjungan rumah|dalam bentuk tabel""")
TUJUAN = _daftar("""agar mudah dipahami|supaya biaya tetap rendah|untuk mengurangi kesalahan|demi keterbukaan informasi|
agar bisa diulang tahun depan|untuk menjawab keluhan|supaya hasilnya bisa dibandingkan|sebagai bahan rapat|
untuk melatih ketelitian|agar tidak ada yang terlewat|supaya pekerjaan lebih merata|untuk memenuhi syarat kelulusan|
sebagai dasar perbaikan|agar keputusan lebih adil|untuk menghemat waktu""")
PENGGANTI = """lumayan ringkas kerap rupanya sekilas serentak bertahap utama lazim rinci cermat lugas matang unik
tertulis lisan awal akhir sejenis serupa khusus umum pokok pelengkap terbaru semula setempat berkala""".split()


def kalimat(acak: random.Random) -> list[str]:
    """Susunan dan panjangnya berbeda-beda, supaya dua dokumen tidak mirip hanya karena polanya sama."""
    bagian = [acak.choice(PELAKU), acak.choice(SIFAT_ORANG), acak.choice(KERJA), acak.choice(BENDA), acak.choice(SIFAT_BENDA)]
    if acak.random() < 0.5:
        bagian.insert(0, acak.choice(PEMBUKA))
    if acak.random() < 0.6:
        bagian.append(acak.choice(CARA))
    if acak.random() < 0.5:
        bagian.append(acak.choice(TUJUAN))
    return " ".join(bagian).capitalize().split()


def paragraf(daftar: list[list[str]], isi: int = 5) -> str:
    """Rangkai kalimat menjadi paragraf berisi lima kalimat."""
    jadi = [" ".join(kata) + "." for kata in daftar]
    return "\n\n".join(" ".join(jadi[i:i + isi]) for i in range(0, len(jadi), isi))
