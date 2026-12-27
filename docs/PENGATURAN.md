# Pengaturan

Semuanya opsional dan dibaca dari variabel lingkungan saat aplikasi mulai. Nilai yang tidak boleh membuat aplikasi
berhenti dengan pesan yang menyebut nama pengaturannya.

```bash
ANALYSIS_SECONDS=60 ALLOW_REGISTRATION=false docker compose up --detach
```

## Aplikasi

| Nama | Bawaan | Boleh diisi | Arti |
|---|---|---|---|
| `ANALYSIS_SECONDS` | `30` | 1–300 | Laporan yang lebih lama dari ini dihentikan |
| `PARALLEL` | `2` | 1–8 | Laporan yang dikerjakan bersamaan |
| `SESSION_HOURS` | `12` | 1–168 | Lama sesi masuk berlaku |
| `ALLOW_REGISTRATION` | `true` | `true`, `false` | Orang boleh mendaftar sendiri |
| `COOKIE_SECURE` | `false` | `true`, `false` | Cookie hanya dikirim lewat HTTPS |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | Dipisah koma | Alamat yang boleh dipakai membuka aplikasi |
| `FORWARDED_ALLOW_IPS` | `127.0.0.1` | Alamat IP | Proksi yang dipercaya menyebut alamat pengunjung |
| `DATABASE_URL` | `sqlite:///icalora.db` | SQLite | Letak basis data; di Docker sudah diatur ke volume `data` |

Satu laporan terberat yang mungkin (11 dokumen, masing-masing 500 KB) memakai sekitar 240 MB memori. Bila `PARALLEL`
dinaikkan, naikkan juga `mem_limit` di `compose.yaml`.

## Docker

| Nama | Bawaan | Arti |
|---|---|---|
| `PORT` | `8000` | Port di komputer Anda |

## Yang diatur dari halaman Admin

Disimpan di basis data dan langsung berlaku tanpa menyalakan ulang aplikasi.

| Batas | Bawaan | Paling tinggi |
|---|---|---|
| Dokumen per orang | 50 | 1000 |
| Ukuran dokumen | 200 KB | 500 KB |
| Laporan tersimpan per orang | 100 | 1000 |
| Laporan menunggu per orang | 5 | 50 |

Menurunkan batas tidak menghapus apa pun. Orang yang sudah melewatinya hanya tidak bisa menambah.
