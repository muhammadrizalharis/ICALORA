<!-- ╔══════════════════════════════════════════════════════════════════╗ -->
<!--                            ICALORA README                            -->
<!-- ╚══════════════════════════════════════════════════════════════════╝ -->

<div align="center">

<img src="docs/assets/readme-header.svg" width="100%" alt="ICALORA — Academic Integrity Toolkit by MRH INNOVEX" />

<img src="docs/assets/readme-ketik.svg" width="620" alt="Where scholarship meets truth. Pembanding teks, pemeriksa sitasi, dan gaya tulis." />

<br/>

<p>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-brightgreen?style=for-the-badge" alt="Lisensi MIT" /></a>
  <img src="https://img.shields.io/badge/edisi-Terbuka-4F46E5?style=for-the-badge" alt="Edisi terbuka" />
  <img src="https://img.shields.io/badge/data-Milik%20Sendiri-blueviolet?style=for-the-badge" alt="Data milik sendiri" />
</p>

<p>
  <img src="https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/React-20232A?style=flat-square&logo=react&logoColor=61DAFB" alt="React" />
  <img src="https://img.shields.io/badge/Vite-646CFF?style=flat-square&logo=vite&logoColor=white" alt="Vite" />
  <img src="https://img.shields.io/badge/Tailwind%20CSS-0F172A?style=flat-square&logo=tailwindcss&logoColor=38BDF8" alt="Tailwind CSS" />
  <img src="https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white" alt="SQLite" />
  <img src="https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white" alt="Docker" />
  <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white" alt="TypeScript" />
</p>

</div>

---

<div align="center">

**Produk:** `ICALORA` &nbsp;·&nbsp; **Perusahaan:** `MRH INNOVEX`

*"ICALORA — Where scholarship meets truth."*

</div>

Alat bantu integritas akademik yang berjalan di komputer sendiri: **membandingkan dokumen milik Anda**,
**mencocokkan sitasi dengan daftar pustaka**, dan **menghitung statistik gaya tulis**. Cara hitungnya terbuka dan
dijelaskan, lengkap dengan batasannya.

> Angka kemiripan bukan bukti plagiarisme. ICALORA menunjukkan potongan yang sama supaya bisa dibaca orang, bukan
> memutuskan siapa yang bersalah.

---

## Daftar Isi

- [Bedanya dengan versi asli](#bedanya-dengan-versi-asli)
- [Fitur](#fitur)
- [Mulai Cepat](#mulai-cepat)
- [Arsitektur](#arsitektur)
- [Prinsip Utama](#prinsip-utama)
- [Dokumentasi](#dokumentasi)
- [Struktur Proyek](#struktur-proyek)
- [Pengujian](#pengujian)
- [Berkontribusi](#berkontribusi)
- [Hak Cipta dan Lisensi](#hak-cipta-dan-lisensi)

---

## Bedanya dengan versi asli

Repositori ini adalah edisi terbuka dari ICALORA-LABS. Kodenya ditulis terpisah dari awal dan tidak memuat bagian apa pun
dari versi asli.

| Aspek | Edisi terbuka ini | Versi asli |
|---|---|---|
| **Kode** | Terbuka, lisensi MIT | Privat |
| **Dibandingkan dengan** | Dokumen yang Anda simpan sendiri | Korpus open-access |
| **Fitur AI** | Tidak ada, [dengan alasan](docs/METODE.md#mengapa-tidak-ada-pendeteksi-tulisan-ai) | Ada |
| **Kebutuhan** | Satu container, tanpa internet | Beberapa layanan data dan model AI |
| **Metode** | Dari literatur umum, dijelaskan di [METODE](docs/METODE.md) | Berbeda, dan tidak dijelaskan di sini |

---

## Fitur

| Fitur | Deskripsi |
|---|---|
| **Pembanding dokumen** | Satu dokumen dengan sampai 10 pembanding. Potongan yang sama ditandai berdampingan. |
| **Tiga ukuran** | Salinan persis, rangkaian tiga kata, dan kosakata, masing-masing dengan cara hitungnya. |
| **Pengecualian** | Kutipan bertanda petik dan daftar pustaka bisa tidak ikut dihitung. |
| **Pemeriksa sitasi** | Gaya APA dan nomor. Menunjukkan yang tanpa pasangan, tidak disitasi, dan tidak lengkap. |
| **Statistik gaya tulis** | Panjang kalimat, keragaman kata, LIX, dan rangkaian yang berulang. |
| **Koleksi pribadi** | Tempel teks atau unggah `.txt` dan `.md`, lalu kelompokkan dalam folder. |
| **Laporan** | Bisa dibuka lagi, dan diunduh sebagai HTML atau Markdown. |
| **Admin** | Batas pemakaian, pengguna, dan catatan audit. Isi dokumen tidak terlihat oleh admin. |

<img src="docs/assets/laporan.png" width="100%" alt="Laporan perbandingan: potongan yang sama ditandai di kedua sisi" />

<table>
<tr>
<td width="50%"><img src="docs/assets/sitasi.png" alt="Laporan sitasi: yang tanpa pasangan dan tidak lengkap" /></td>
<td width="50%"><img src="docs/assets/gaya.png" alt="Statistik gaya tulis" /></td>
</tr>
</table>

---

## Mulai Cepat

Cukup dengan Docker:

```bash
git clone https://github.com/muhammadrizalharis/ICALORA.git
cd ICALORA
./scripts/mulai.sh admin
```

Skrip itu membangun aplikasi, menunggu sampai siap, lalu meminta kata sandi untuk admin pertama. Buka
**http://localhost:8000**.

<details>
<summary>Ingin langsung berisi data contoh?</summary>

Jalankan skripnya tanpa nama admin, lalu isi datanya. Kata sandi semua akun demo ditampilkan di akhir.

```bash
./scripts/mulai.sh
docker compose exec -T icalora python - < contoh/isi_demo.py
```

</details>

<details>
<summary>Tanpa Docker (untuk mengembangkan)</summary>

Butuh Python 3.12 dan Node.js 22.

```bash
./scripts/kembangkan.sh
```

</details>

<details>
<summary>Dari terminal</summary>

```bash
node contoh/bandingkan.mjs NAMA_PENGGUNA tugas.md sumber.txt --keluar hasil.html
```

</details>

---

## Arsitektur

```mermaid
flowchart LR
    U["Pengguna"] --> FE["React"]
    FE -->|"/api"| API["FastAPI"]
    API --> DB[("SQLite")]
    W["Antrean laporan"] --> DB
    W -->|"proses terpisah, dibatasi waktunya"| A["Analisis"]
    A --> A1["Pembanding"]
    A --> A2["Sitasi"]
    A --> A3["Gaya tulis"]

    style U fill:#4F46E5,stroke:#4338CA,color:#ffffff
    style A fill:#06B6D4,stroke:#0891B2,color:#082F49
```

---

## Prinsip Utama

1. **Jujur ke pengguna.** Setiap angka punya penjelasan, dan [kesalahannya diukur](docs/METODE.md#seberapa-tepat).
2. **Milik sendiri.** Dokumen hanya dibandingkan dengan dokumen pemiliknya, dan tidak pernah dikirim ke luar.
3. **Bisa diperiksa.** Yang dilaporkan selalu berupa potongan yang bisa dibaca, bukan tebakan.

---

## Dokumentasi

| Dokumen | Isi |
|---|---|
| [**Metode**](docs/METODE.md) | Cara menghitung, ketepatannya, batasannya, dan rujukannya |
| [Panduan pengguna](docs/PANDUAN-PENGGUNA.md) | Menyimpan, membandingkan, dan membaca hasilnya |
| [Arsitektur](docs/ARSITEKTUR.md) | Perjalanan sebuah laporan dan alasan rancangannya |
| [API](docs/API.md) | Semua jalur API |
| [Keamanan](docs/KEAMANAN.md) | Yang dilindungi dan yang belum |
| [Pengaturan](docs/PENGATURAN.md) | Semua variabel lingkungan dan batas |
| [Pengembangan](docs/PENGEMBANGAN.md) | Menjalankan, menguji, dan mengubah kode |

---

## Struktur Proyek

```text
backend/app/
  analysis/     pembanding, sitasi, dan gaya tulis
  services/     dokumen, laporan, antrean, dan akun
  api/          jalur API
  core/         pengaturan, keamanan, dan basis data
  models/       tabel basis data
backend/tests/  pengujian server dan analisis
frontend/src/   tampilan React
evaluasi/       mengukur ketepatan pada data buatan
contoh/         klien terminal dan data contoh
e2e/            uji alur lewat peramban dan percobaan serangan
scripts/        memasang, memeriksa, dan mencadangkan
docs/           penjelasan metode, rancangan, dan API
```

---

## Pengujian

```bash
./scripts/periksa.sh    # semua pemeriksaan
./scripts/uji-alur.sh   # alur lengkap lewat peramban, dan percobaan serangan
```

---

## Berkontribusi

Laporan masalah dan perbaikan dipersilakan. Baca [`CONTRIBUTING.md`](CONTRIBUTING.md) terlebih dahulu. Untuk celah
keamanan, ikuti [`SECURITY.md`](SECURITY.md).

---

## Hak Cipta dan Lisensi

| | |
|---|---|
| **Kode di repositori ini** | Lisensi [MIT](LICENSE), © 2026 Muhammad Rizal Haris. Bebas dipakai dan diubah. |
| **ICALORA-LABS** | © 2026 MRH INNOVEX. Privat, dan bukan bagian dari repositori ini. |
| **Nama dan banner** | ICALORA dan MRH INNOVEX tetap milik pemiliknya, tidak termasuk lisensi MIT. |

<div align="center">

<br/>

<img src="docs/assets/readme-footer.svg" width="100%" alt="" />

<sub>© 2026 <b>MRH INNOVEX</b> · ICALORA — edisi terbuka, lisensi MIT</sub>

</div>
