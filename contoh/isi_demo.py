"""Isi basis data dengan akun, dokumen, dan laporan contoh, supaya semua halaman bisa langsung dilihat.

    docker compose exec -T icalora python - < contoh/isi_demo.py

Hanya untuk mencoba. Nama orang, hasil penelitian, dan rujukannya karangan. Kata sandi dibuat acak setiap kali.
"""
import secrets
import sys

from app.core.config import load
from app.core.database import make_engine, prepare
from app.models import Folder, Kind, Role, User
from app.services import documents, reports
from app.services.accounts import create_user
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

SUMBER = """# Kebiasaan mencatat di kelas

Mencatat dengan tangan masih dipakai banyak siswa walaupun gawai tersedia di hampir setiap meja. Pengamatan selama enam \
minggu di tiga kelas menunjukkan bahwa siswa yang menulis ringkasan dengan kalimat sendiri lebih mudah mengingat isi \
pelajaran pada pekan berikutnya. Sebaliknya, siswa yang menyalin papan tulis apa adanya sering lupa bagian yang penting.

Guru dapat membantu dengan memberi jeda dua menit setelah setiap pokok bahasan. Jeda itu dipakai siswa untuk menulis satu \
kalimat ringkasan dan satu pertanyaan. Cara ini tidak membutuhkan alat tambahan dan bisa langsung dicoba besok pagi.

Catatan yang baik juga perlu dibaca ulang. Siswa yang membuka catatannya dua kali dalam sepekan menjawab lebih banyak soal \
dengan benar dibandingkan siswa yang hanya membacanya sehari sebelum ujian.
"""
TUGAS = """# Tugas kelompok: belajar lebih teratur

Kelompok kami memilih topik ini karena jadwal ujian semakin padat. Kami mewawancarai delapan teman sekelas dan mencatat \
kebiasaan mereka selama dua minggu.

Pengamatan selama enam minggu di tiga kelas menunjukkan bahwa siswa yang menulis ringkasan dengan kalimat sendiri lebih \
mudah mengingat isi pelajaran pada pekan berikutnya. Hal itu sejalan dengan jawaban teman-teman kami.

Seperti ditulis Rahmawati (2022), "guru dapat membantu dengan memberi jeda dua menit setelah setiap pokok bahasan". Kami \
mencobanya dalam belajar kelompok, dan hasilnya terasa lebih santai.

Membaca ulang catatan juga penting. Teman yang membuka catatannya dua kali dalam sepekan menjawab lebih banyak soal dengan \
benar dibandingkan teman yang hanya membacanya sehari sebelum ujian.
"""
DRAF = """# Pengaruh jeda singkat terhadap daya ingat siswa

## Pendahuluan

Daya ingat siswa menurun bila pelajaran berlangsung tanpa jeda (Santoso, 2021). Menurut Rahmawati dan Pratama (2022), jeda \
dua menit sudah cukup untuk menulis ringkasan. Pendapat lain menyebut waktu yang lebih panjang (Lestari, 2018; Wijaya dkk., \
2020). Badan Contoh Nasional (2023) menyarankan jeda setiap dua puluh menit.

## Metode

Penelitian ini mengikuti rancangan Hidayat (2019). Dua kelas belajar dengan jeda dan dua kelas lain tanpa jeda. Setiap siswa \
mengerjakan sepuluh soal pada akhir pekan pertama, kedua, dan keempat. Soalnya disusun bersama guru dan diuji lebih dulu pada \
kelas lain yang tidak ikut dalam penelitian, supaya tingkat kesulitannya kurang lebih sama dari pekan ke pekan.

## Daftar Pustaka

Badan Contoh Nasional. (2023). Pedoman jam belajar. Penerbit Karangan.

Kusuma, A. (2017). Belajar tanpa gawai. Penerbit Karangan.

Lestari, F. (2019). Jeda dan perhatian. Jurnal Karangan, 4(1), 12–20.

Rahmawati, D., & Pratama, Y. (2022). Ringkasan dua menit. Jurnal Karangan, 7(2), 33–41.

Santoso, B. (2021). Lupa yang bisa dicegah

Wijaya, R., Utami, S., & Hakim, L. (2020). Istirahat di sela pelajaran. Jurnal Karangan, 5(3), 1–9.
"""


def main() -> int:
    engine = make_engine(load().database_url)
    prepare(engine)
    sandi = secrets.token_urlsafe(12)
    with sessionmaker(engine).begin() as db:
        if db.scalar(select(User.id).limit(1)):
            print("Basis data sudah berisi akun, tidak ada yang diubah.", file=sys.stderr)
            return 1
        create_user(db, "demo-admin", "Admin Demo", sandi, Role.ADMIN)
        create_user(db, "budi", "Budi Santoso", sandi)
        ani = create_user(db, "ani", "Ani Rahmawati", sandi)
        sumber, skripsi = (Folder(owner_id=ani.id, name=nama) for nama in ("Bahan bacaan", "Skripsi"))
        db.add_all([sumber, skripsi])
        db.flush()
        asal = documents.add(db, ani, "Kebiasaan mencatat di kelas", sumber.id, SUMBER)
        tugas = documents.add(db, ani, "Tugas kelompok pekan 3", None, TUGAS)
        draf = documents.add(db, ani, "Draf bab 1 dan 2", skripsi.id, DRAF)
        # Laporannya dikerjakan oleh aplikasi yang sedang berjalan, seperti laporan biasa.
        pilihan = {"min_words": 8, "skip_quotes": True, "skip_references": True}
        reports.create(db, ani, Kind.STYLE, [draf.id], {})
        reports.create(db, ani, Kind.CITATIONS, [draf.id], {"style": "auto"})
        reports.create(db, ani, Kind.COMPARE, [tugas.id, asal.id, draf.id], pilihan)
    print("Siap: ani (berisi contoh), budi (kosong), demo-admin (admin)")
    print(f"Kata sandi semuanya: {sandi}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
