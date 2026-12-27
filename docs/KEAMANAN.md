# Keamanan

Cara melaporkan celah ada di [`SECURITY.md`](../SECURITY.md). Halaman ini menjelaskan apa yang sudah dilindungi,
bagaimana caranya, dan apa yang belum.

## Yang dilindungi

Letak ditulis relatif terhadap `backend/app/`.

| Ancaman | Perlindungan | Letak |
|---|---|---|
| Membaca dokumen orang lain | Tiap pencarian disaring menurut pemilik, juga untuk admin. "Milik orang lain" dan "tidak ada" dijawab sama. | `api/documents.py`, `api/reports.py` |
| Berkas berbahaya | Isinya harus teks UTF-8 tanpa karakter kendali. Tidak pernah ditulis sebagai berkas, dan namanya hanya menjadi judul. | `services/documents.py` |
| Teks yang membuat server macet | Lama analisis sebanding dengan panjang teks, berjalan di proses terpisah, dan dimatikan bila melewati batas waktu. | `analysis/`, `services/worker.py` |
| Skrip yang disisipkan (XSS) | React menampilkan teks apa adanya dan CSP hanya mengizinkan skrip milik aplikasi. | `core/middleware.py` |
| Skrip di dalam laporan unduhan | Semua teks dinetralkan. Berkas HTML-nya juga memuat larangan menjalankan skrip. | `services/export.py` |
| Mengangkat diri menjadi admin | Peran tidak bisa dikirim saat mendaftar. Hanya admin yang bisa mengubahnya, dan tercatat. | `api/admin.py` |
| Kebocoran basis data | Kata sandi disimpan sebagai hash scrypt bergaram, token sesi sebagai sidik SHA-256. | `core/security.py` |
| Menebak kata sandi | Dibatasi 5 kali gagal per akun dan 50 kali per alamat dalam 15 menit. | `api/auth.py` |
| Mencari nama akun yang ada | Jawabannya sama untuk akun yang ada dan yang tidak ada, dan hash tetap dihitung supaya lamanya mirip. | `services/accounts.py` |
| Permintaan dari situs lain (CSRF) | Cookie `SameSite=Strict`, ditambah header wajib yang tidak bisa dipasang situs lain. | `core/middleware.py` |
| Domain palsu ke komputer lokal (DNS rebinding) | Hanya nama di `ALLOWED_HOSTS` yang dilayani. | `core/middleware.py` |
| Menghapus jejak | Catatan audit dijaga pemicu basis data, sehingga kode aplikasi tidak bisa mengubah atau menghapusnya. | `core/pemicu.sql` |
| Menghabiskan server | Batas ukuran permintaan, jumlah dokumen dan laporan, laporan yang menunggu, memori, dan jumlah proses. | `core/middleware.py`, `compose.yaml` |

Aplikasi tidak menjalankan kode pengguna, tidak memanggil shell, dan tidak membuka alamat internet apa pun. Container
berjalan sebagai pengguna biasa, tanpa hak istimewa, dan berkas aplikasinya hanya bisa dibaca.

Yang bisa dibuka tanpa masuk hanya `/api/health`, `/api/auth/config`, `/api/auth/login`, `/api/auth/register`,
`/api/openapi.json`, dan berkas tampilan. Pengujian gagal bila ada jalur lain yang terbuka.

## Cara menghapus data

- **Dokumen:** isinya dan semua laporan yang memakainya terhapus, dan ruangnya di berkas basis data ditimpa nol. Jejaknya
  di permukaan disk (misalnya pada SSD) di luar kendali aplikasi.
- **Akun:** menu Akun, bagian Hapus akun. Semua dokumen, folder, dan laporan ikut terhapus. Yang tersisa hanya nama
  pengguna di catatan audit.
- Cadangan yang sudah dibuat sebelumnya tetap memuat data lama. Hapus sendiri bila perlu.

## Yang belum dilindungi

- **Basis data tidak dienkripsi.** Siapa pun yang mengelola komputernya bisa membaca semua dokumen. Tidak ada enkripsi
  yang menyembunyikannya dari pengelola.
- **Tidak ada verifikasi email atau dua langkah.** Tutup pendaftaran dengan `ALLOW_REGISTRATION=false` bila tidak ingin
  orang mendaftar sendiri.
- **Saat mendaftar, nama yang sudah dipakai akan ditolak,** jadi keberadaan sebuah nama bisa dicoba dari sana.
  Pendaftaran dibatasi 10 kali per jam per alamat.
- **Orang lain bisa mengunci akun Anda selama 15 menit** dengan sengaja salah sandi lima kali. Sesi yang sudah terbuka
  tidak terpengaruh.
- **Hitungan percobaan disimpan di memori,** jadi kembali nol saat aplikasi dinyalakan ulang.
- **Banyak akun bisa mengisi penyimpanan.** Batasnya per orang, bukan untuk semua orang bersama-sama.
- **Catatan audit bisa diubah** oleh orang yang punya akses langsung ke berkas basis data.

## Bila ingin dibuka ke jaringan

Bawaannya hanya bisa dibuka dari komputer yang menjalankannya. Sebelum mengubah itu:

1. Pasang proksi HTTPS di depan aplikasi, misalnya Caddy atau Nginx. Jangan membuka port aplikasi langsung ke jaringan.
2. Isi `COOKIE_SECURE=true` dan `ALLOWED_HOSTS` dengan domain Anda.
3. Isi `FORWARDED_ALLOW_IPS` dengan alamat proksi seperti yang terlihat oleh aplikasi. Tanpa ini, semua orang terhitung
   dari satu alamat. Jangan diisi `*`, karena alamat pengirim jadi bisa dipalsukan.
4. Pertimbangkan `ALLOW_REGISTRATION=false`.
5. Jadwalkan `scripts/cadangkan.sh`, lalu coba pulihkan sekali.
