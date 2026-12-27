# Panduan pengguna

## Membuat akun

Buka aplikasi, tekan **Belum punya akun? Daftar**, lalu isi nama dan kata sandi minimal 10 huruf. Bila tombol itu tidak
ada, pendaftaran sedang ditutup. Hubungi admin.

## Menyimpan dokumen

Buka menu **Dokumen**, lalu tempel teksnya atau unggah berkas `.txt` dan `.md`. Beberapa berkas bisa diunggah sekaligus.

- Dari Word: **Simpan Sebagai → Teks Biasa**, pilih **UTF-8**. Menyalin dan menempel isinya juga bisa.
- Dari PDF: salin teksnya, lalu periksa. Kata yang terpotong di akhir baris sebaiknya disambung dulu.
- Folder membantu mengelompokkan, misalnya "Bahan bacaan" dan "Draf". Menghapus folder tidak menghapus isinya.

Isi dokumen tidak bisa disunting setelah disimpan. Simpan versi baru sebagai dokumen baru.

## Membandingkan

1. Buka **Bandingkan** dan pilih dokumen yang diperiksa.
2. Centang sampai 10 pembanding. **Pilih semua** mengambil satu folder sekaligus.
3. Atur **potongan terpendek**. Bawaannya 8 kata. Naikkan bila terlalu banyak ungkapan umum yang ditandai.
4. Tekan **Bandingkan**.

<img src="assets/laporan.png" width="100%" alt="Laporan perbandingan dengan potongan yang sama ditandai di kedua sisi" />

Tombol **Sebelumnya** dan **Berikutnya** berpindah antarpotongan dan menggulir kedua teks sekaligus. Potongan juga bisa
diklik.

Cara membaca angkanya:

| Yang terlihat | Kemungkinan artinya |
|---|---|
| Sama persis tinggi | Ada salinan, kutipan tanpa tanda petik, atau dua versi dari tulisan yang sama |
| Sama persis rendah, tiga kata tinggi | Salinan yang beberapa katanya diganti |
| Hanya kosakata yang tinggi | Topiknya sama. Biasanya bukan masalah |
| Semuanya rendah | Tidak ada yang mirip menurut hitungan ini. Parafrase tetap mungkin |

Baca potongannya sebelum menyimpulkan. Penjelasan lengkap dan batasannya ada di [METODE](METODE.md).

## Memeriksa sitasi

Buka **Sitasi**, pilih dokumen, lalu tekan **Periksa**. Supaya terbaca dengan benar:

- judul daftar pustaka ditulis di baris sendiri, misalnya "Daftar Pustaka";
- satu rujukan satu baris, atau dipisah baris kosong.

| Hasil | Yang perlu dilakukan |
|---|---|
| Tanpa pasangan | Tambahkan ke daftar pustaka, atau betulkan nama dan tahunnya |
| Lebih dari satu | Bedakan dengan huruf, misalnya 2019a dan 2019b |
| Tidak pernah disitasi | Sitasi di dalam teks, atau hapus dari daftar pustaka |
| Belum ada: sumber | Tambahkan nama jurnal, penerbit, atau alamat situsnya |

Pemeriksa ini kadang salah, misalnya membaca "(Makassar, 2019)" sebagai sitasi.

## Statistik gaya tulis

Buka sebuah dokumen, lalu tekan **Hitung gaya tulis**. Gunakan untuk menemukan kalimat yang terlalu panjang dan kata yang
terlalu sering diulang. Angkanya tidak menunjukkan siapa atau apa yang menulis.

## Mengunduh laporan

Setiap laporan bisa diunduh sebagai HTML (untuk dicetak atau dibuka di peramban) dan Markdown. Laporan tetap tersimpan
sampai dihapus, atau sampai salah satu dokumennya dihapus.

## Untuk admin

Menu **Admin** berisi tiga hal:

- **Batas pemakaian** untuk semua orang, langsung berlaku setelah disimpan.
- **Pengguna:** mengubah peran atau menonaktifkan akun. Akun yang dinonaktifkan langsung keluar dari semua perangkat.
  Yang terlihat hanya jumlah dokumen dan laporannya, bukan judul atau isinya.
- **Catatan audit:** siapa melakukan apa, termasuk percobaan masuk yang gagal.

Admin dibuat lewat terminal:

```bash
docker compose exec icalora python -m app.cli buat-admin NAMA_PENGGUNA "Nama Lengkap"
```

## Bila ada masalah

| Pesan atau masalah | Yang bisa dilakukan |
|---|---|
| "Berkas ini bukan teks UTF-8" | Simpan ulang sebagai UTF-8. Berkas Word dan PDF tidak bisa diunggah langsung. |
| "Dihentikan karena melewati … detik" | Pakai dokumen yang lebih pendek atau pembanding yang lebih sedikit. |
| "Koleksi Anda penuh" | Hapus dokumen yang tidak dipakai, atau minta admin menaikkan batas. |
| "Terlalu banyak percobaan" | Tunggu 15 menit, lalu coba lagi. |
| "Invalid host header" | Buka lewat alamat yang terdaftar di `ALLOWED_HOSTS`. |
| Lupa kata sandi | Edisi ini belum punya pemulihan kata sandi. |
