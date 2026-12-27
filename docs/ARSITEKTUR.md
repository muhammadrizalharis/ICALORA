# Arsitektur

## Perjalanan sebuah laporan

1. Pengguna memilih dokumen dan aturan. `schemas/report.py` memeriksa isiannya, lalu `services/reports.py` memastikan
   semua dokumen milik orang itu dan batasnya belum terlampaui.
2. Laporan disimpan dengan status `waiting`, dan permintaan web langsung selesai.
3. `services/worker.py` mengambil laporan terlama. Satu orang hanya bisa punya satu laporan yang berjalan, supaya tidak
   ada yang memakai semua tempat.
4. Analisisnya berjalan di proses terpisah (`analysis/isolated.py`). Bila melewati `ANALYSIS_SECONDS`, prosesnya dimatikan
   dan laporannya ditandai gagal.
5. Hasilnya disimpan sebagai JSON. Halaman laporan memeriksa statusnya sampai selesai.

## Bagian-bagiannya

| Folder | Tugas |
|---|---|
| `backend/app/analysis/` | Semua hitungan. Fungsi murni dari teks ke angka, tanpa basis data dan tanpa pustaka luar. |
| `backend/app/services/` | Aturan aplikasi: akun, dokumen, laporan, antrean, dan ekspor. |
| `backend/app/api/` | Jalur API: memeriksa hak dan membentuk jawaban. |
| `backend/app/core/` | Pengaturan, basis data, keamanan, dan pemeriksaan setiap permintaan. |
| `frontend/src/` | Tampilan React. Hasil build-nya disajikan oleh server yang sama. |
| `evaluasi/` | Mengukur ketepatan `analysis/` pada data buatan. |

## Keputusan rancangan

| Keputusan | Alasan |
|---|---|
| Laporan menyimpan letak huruf, bukan salinan teks | Teks hanya tersimpan di satu tempat. Menghapus dokumen benar-benar menghapus isinya, dan laporan yang memakainya ikut terhapus. |
| Isi dokumen tidak bisa disunting | Letak huruf di laporan lama akan salah. Versi baru disimpan sebagai dokumen baru. |
| Proses terpisah, bukan utas | Utas Python tidak bisa dihentikan paksa. Harganya sekitar sepersepuluh detik untuk menyalakan proses. |
| Laporan yang terputus tidak diulang sendiri | Bila isi dokumennya yang membuat aplikasi mati, pengulangan otomatis akan membuatnya mati terus. |
| Server mengirim potongan teks, bukan letak huruf | Python menghitung emoji sebagai satu huruf, JavaScript dua. Potongan teks tidak bisa salah letak. |
| Berkas dikirim mentah, bukan `multipart` | Tidak butuh pustaka tambahan, dan tidak pernah ditulis sebagai berkas di server. |
| Admin tidak punya jalur untuk membaca dokumen | Mengelola pengguna tidak membutuhkannya. |
| Satu proses web, satu berkas SQLite | Cukup untuk satu kelas atau kelompok riset. Untuk banyak server dibutuhkan basis data dan antrean terpisah. |

## Menambah jenis laporan

1. Tulis fungsinya di `backend/app/analysis/`, lalu daftarkan di `analyse()`.
2. Tambahkan namanya di `Kind`, ringkasannya di `services/reports.py`, dan bentuk unduhannya di `services/export.py`.
3. Tambahkan jalurnya di `api/reports.py` dan tampilannya di `ReportView.tsx`.
4. Tambahkan teks berat yang sesuai di `tests/test_beban.py`.
