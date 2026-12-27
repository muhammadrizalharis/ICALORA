# Pengembangan

Butuh Python 3.12, Node.js 22, dan Docker (hanya untuk uji alur).

```bash
./scripts/kembangkan.sh   # API di port 8000, tampilan di http://localhost:5173
./scripts/periksa.sh      # pemeriksaan sebelum mengirim perubahan
./scripts/uji-alur.sh     # alur lengkap dan percobaan serangan, di container sementara
```

Uji alur butuh Playwright:

```bash
pip install -r e2e/requirements.txt && playwright install chromium
```

## Letak perubahan

| Ingin mengubah | Mulai dari |
|---|---|
| Cara membandingkan | `backend/app/analysis/`, lalu ukur lagi dengan `python -m evaluasi` |
| Gaya sitasi yang dikenali | `backend/app/analysis/citations.py` dan `bibliography.py` |
| Isian atau batas API | `backend/app/schemas/` |
| Jalur API | `backend/app/api/` |
| Halaman | `frontend/src/pages/`, lalu daftarkan di `App.tsx` dan `Layout.tsx` |

## Pengujian

| Folder | Yang diuji |
|---|---|
| `backend/tests/` | Analisis, API, hak akses, antrean, dan kecocokan dokumen dengan kode |
| `frontend/src/lib/format.test.ts` | Fungsi tampilan, dengan penguji bawaan Node.js |
| `e2e/test_alur.py` | Alur lengkap lewat peramban, termasuk layar 360 piksel dan papan ketik |
| `e2e/test_serangan.py` | Percobaan serangan terhadap container yang berjalan |

## Kebiasaan di kode ini

- `analysis/` tidak menyentuh basis data dan tidak memakai pustaka luar.
- Regex di `analysis/` tidak boleh punya dua cara untuk mencocokkan huruf yang sama. Setiap regex baru yang memakai `+` atau
  `*` butuh teks berat di `tests/test_beban.py`.
- Semua jalur API baru wajib masuk. Pengujian gagal bila ada jalur terbuka yang tidak terdaftar.
- Pesan kesalahan untuk pengguna ditulis dalam bahasa Indonesia.
- Setelah mengubah API: `PYTHONPATH=backend python scripts/tulis_api.py`.
- Setelah mengubah analisis: `PYTHONPATH=backend python -m evaluasi --tulis`.

## Mengubah tabel

Edisi ini belum memakai migrasi. Tabel baru dibuat otomatis, tetapi perubahan pada tabel yang sudah ada tidak. Saat
mengembangkan, hapus `backend/icalora.db` agar dibuat ulang. Bila datanya sudah dipakai orang, tambahkan Alembic lebih
dulu.

## Mencadangkan dan memulihkan

```bash
./scripts/cadangkan.sh                           # ke folder cadangan/
./scripts/pulihkan.sh cadangan/icalora-....db    # data sekarang dicadangkan dulu
```

Berkas yang rusak ditolak sebelum data lama diganti. Jangan meng-commit folder `cadangan/`. Isinya data pengguna.
