# API

> Berkas ini dibuat otomatis oleh `scripts/tulis_api.py`. Jangan disunting langsung.

- Semua jalur selain bertanda 🔓 butuh cookie sesi dari `POST /api/auth/login`.
- Permintaan selain `GET` wajib menyertakan header `X-Requested-With: icalora`.
- Kesalahan dikirim sebagai `{"detail": "pesan"}`. Bentuk lengkapnya tersedia di `/api/openapi.json` 🔓.
- "Tidak ada" dan "milik orang lain" dijawab sama, yaitu 404.
- Contoh pemakaian ada di `contoh/bandingkan.mjs`.

## Sistem

### `GET /api/health` 🔓

### `GET /api/overview`

## Akun

### `GET /api/auth/config` 🔓

### `POST /api/auth/register` 🔓

| Isian | Bentuk | Wajib |
|---|---|---|
| `username` | teks | ya |
| `name` | teks | ya |
| `password` | teks (paling banyak 128 huruf) | ya |

### `POST /api/auth/login` 🔓

| Isian | Bentuk | Wajib |
|---|---|---|
| `username` | teks | ya |
| `password` | teks (paling banyak 128 huruf) | ya |

### `POST /api/auth/logout`

### `GET /api/auth/me`

### `POST /api/auth/password`

| Isian | Bentuk | Wajib |
|---|---|---|
| `old` | teks (paling banyak 128 huruf) | ya |
| `new` | teks (paling banyak 128 huruf) | ya |

### `POST /api/auth/close`

Hapus akun sendiri beserta semua dokumen dan laporannya.

| Isian | Bentuk | Wajib |
|---|---|---|
| `password` | teks (paling banyak 128 huruf) | ya |

## Dokumen

### `GET /api/folders`

### `POST /api/folders`

| Isian | Bentuk | Wajib |
|---|---|---|
| `name` | teks (paling banyak 120 huruf) | ya |

### `PUT /api/folders/{folder_id}`

| Isian | Bentuk | Wajib |
|---|---|---|
| `name` | teks (paling banyak 120 huruf) | ya |

### `DELETE /api/folders/{folder_id}`

Dokumen di dalamnya tidak ikut terhapus.

### `GET /api/documents`

### `POST /api/documents`

| Isian | Bentuk | Wajib |
|---|---|---|
| `title` | teks (paling banyak 120 huruf) | ya |
| `folder_id` | bilangan atau kosong | tidak |
| `body` | teks (paling banyak 600000 huruf) | ya |

### `POST /api/documents/upload`

Isi berkas dikirim apa adanya. Namanya hanya dipakai sebagai judul, tidak pernah sebagai letak berkas.

| Isian | Bentuk | Wajib |
|---|---|---|
| `name` | teks (paling banyak 255 huruf) | ya |
| `folder_id` | bilangan atau kosong | tidak |
| `(isi permintaan)` | berkas mentah, `application/octet-stream` | ya |

### `GET /api/documents/{document_id}`

### `PUT /api/documents/{document_id}`

| Isian | Bentuk | Wajib |
|---|---|---|
| `title` | teks (paling banyak 120 huruf) | ya |
| `folder_id` | bilangan atau kosong | tidak |

### `DELETE /api/documents/{document_id}`

Laporan yang memakainya ikut terhapus, karena tidak bisa ditampilkan lagi tanpa teksnya.

## Laporan

### `GET /api/reports`

| Isian | Bentuk | Wajib |
|---|---|---|
| `kind` | `compare`, `citations`, `style` atau kosong | tidak |
| `before` | bilangan (≥ 1) atau kosong | tidak |
| `limit` | bilangan (≥ 1, ≤ 100) | tidak |

### `POST /api/reports/compare`

| Isian | Bentuk | Wajib |
|---|---|---|
| `document_id` | bilangan | ya |
| `others` | daftar bilangan (paling sedikit 1 isi, paling banyak 10 isi) | ya |
| `min_words` | bilangan (≥ 5, ≤ 20) | tidak |
| `skip_quotes` | ya/tidak | tidak |
| `skip_references` | ya/tidak | tidak |

### `POST /api/reports/citations`

| Isian | Bentuk | Wajib |
|---|---|---|
| `document_id` | bilangan | ya |
| `style` | `auto`, `apa`, `number` | tidak |

### `POST /api/reports/style`

| Isian | Bentuk | Wajib |
|---|---|---|
| `document_id` | bilangan | ya |

### `GET /api/reports/{report_id}`

### `DELETE /api/reports/{report_id}`

### `GET /api/reports/{report_id}/pairs/{pair}`

### `GET /api/reports/{report_id}/download`

| Isian | Bentuk | Wajib |
|---|---|---|
| `format` | `md`, `html` | tidak |

## Admin

### `GET /api/manage/users`

### `PUT /api/manage/users/{user_id}`

| Isian | Bentuk | Wajib |
|---|---|---|
| `role` | `user`, `admin` | ya |
| `active` | ya/tidak | ya |

### `GET /api/manage/policy`

### `PUT /api/manage/policy`

| Isian | Bentuk | Wajib |
|---|---|---|
| `max_documents` | bilangan (≥ 1, ≤ 1000) | ya |
| `max_document_kb` | bilangan (≥ 1, ≤ 500) | ya |
| `max_reports` | bilangan (≥ 1, ≤ 1000) | ya |
| `max_waiting` | bilangan (≥ 1, ≤ 50) | ya |

### `GET /api/manage/audit`

| Isian | Bentuk | Wajib |
|---|---|---|
| `limit` | bilangan (≥ 1, ≤ 500) | tidak |
