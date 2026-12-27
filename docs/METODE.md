# Metode

Dokumen ini menjelaskan cara ICALORA menghitung, seberapa tepat hasilnya, dan apa yang tidak bisa dilakukannya.
Semua kode analisisnya ada di `backend/app/analysis/`, hanya memakai pustaka bawaan Python, dan ditulis dari
literatur umum yang disebut di [bagian akhir](#rujukan).

> **Angka kemiripan bukan bukti plagiarisme.** Angka itu hanya menyebut berapa banyak kata yang sama. Kutipan sah,
> nama lembaga, dan ungkapan baku juga sama. Sebaliknya, ide yang diambil tanpa menyebut sumber bisa menghasilkan
> angka nol. Yang memutuskan tetap orang yang membaca kedua tulisan.

## Membandingkan dokumen

Laporan perbandingan memuat tiga ukuran yang menjawab pertanyaan berbeda.

| Ukuran | Pertanyaan yang dijawab |
|---|---|
| Sama persis | Bagian mana yang disalin kata demi kata? |
| Rangkaian tiga kata | Seberapa banyak susunan katanya masih sama walau ada yang diganti? |
| Kosakata (TF-IDF) | Apakah topik dan pilihan katanya mirip? |

### Persiapan

1. Teks dipecah menjadi kata. Huruf besar, tanda baca, dan bentuk huruf khusus (misalnya ﬁ) diabaikan. "Anak-anak"
   dihitung satu kata.
2. Pada dokumen yang diperiksa, kata di dalam tanda petik ganda, baris kutipan Markdown (`>`), dan daftar pustaka
   dikecualikan bila pilihannya aktif. Pembandingnya tidak dipotong, supaya kutipan orang lain yang disalin tanpa tanda
   petik tetap terlihat.
3. Tanda petik harus ditutup dalam paragraf yang sama dan paling panjang 2.000 huruf. Tanpa batas itu, satu tanda petik
   yang lupa ditutup bisa menyembunyikan sisa dokumen.

### Sama persis: winnowing

Misalkan potongan terpendek yang dicari adalah *t* = 8 kata.

1. Setiap rangkaian *k* = 5 kata diberi sidik jari berupa bilangan. Sidik dihitung bergulir seperti Karp dan Rabin
   (1987): sidik berikutnya didapat dari yang sebelumnya, bukan dihitung ulang.
2. Dari setiap *w* = 4 sidik yang berurutan, yang terkecil disimpan. Cara ini disebut *winnowing* (Schleimer, Wilkerson,
   dan Aiken, 2003). Karena *w* + *k* − 1 = *t*, dua dokumen yang berbagi 8 kata berurutan pasti menyimpan paling
   sedikit satu sidik yang sama.
3. Setiap sidik yang sama diperiksa kata demi kata, lalu dilebarkan ke kiri dan kanan sampai katanya berbeda. Sidik yang
   kebetulan sama tetapi katanya berbeda gugur di sini.
4. Persentasenya adalah kata yang berada di dalam potongan, dibagi semua kata yang dihitung. Kata yang sama dengan
   beberapa pembanding dihitung sekali.

Hasilnya tepat menurut definisinya: semua rangkaian ≥ *t* kata yang sama ditemukan, dan yang lebih pendek tidak pernah
dilaporkan. `test_sidik_jari.py` membandingkannya dengan cara lambat yang mencoba semua pasangan letak, pada 180
pasangan teks acak. Pengecualiannya satu: bila sebuah rangkaian muncul lebih dari 16 kali di pembanding, yang
diperiksa hanya 16 letak pertama.

### Rangkaian tiga kata

Semua rangkaian tiga kata di dokumen yang diperiksa dikumpulkan, lalu dihitung berapa bagian yang juga ada di
pembanding. Ini ukuran *containment* dari Broder (1997). Bila satu kata diganti, hanya tiga rangkaian yang berubah, jadi
angkanya turun perlahan dan tidak langsung menjadi nol.

### Kosakata

Tiap kata diberi bobot TF-IDF (Salton dan Buckley, 1988): makin sering dipakai di dokumen itu dan makin jarang di
dokumen lain dalam perbandingan yang sama, makin besar bobotnya. Kata umum seperti "yang" dibuang. Kemiripannya adalah
kosinus sudut antara dua daftar bobot. Urutan kata tidak diperhatikan, jadi **angka tinggi di sini biasa terjadi pada dua
tulisan dengan topik sama.**

## Seberapa tepat?

Folder `evaluasi/` membuat pasangan dokumen yang jawabannya diketahui. Tiap dokumen berisi 36 kalimat sendiri dan 24
kalimat dari sumber (sekitar 40% kata), lalu bagian salinannya diubah. Angkanya rata-rata dari 20 pasangan dengan
potongan terpendek 8 kata.

<!-- hasil:salinan -->
| Perlakuan | Dari sumber | Dilaporkan | Tertangkap | Tepat | Tiga kata | Kosakata |
|---|---|---|---|---|---|---|
| tanpa salinan | 0% | 0% | – | 0% | 19% | 74% |
| disalin persis | 40% | 41% | 100% | 99% | 49% | 89% |
| urutan kalimat ditukar | 40% | 39% | 97% | 99% | 42% | 89% |
| disisipi satu kata per kalimat | 42% | 37% | 88% | 99% | 40% | 87% |
| 1 dari 10 kata diganti | 40% | 30% | 73% | 99% | 38% | 84% |
| 3 dari 10 kata diganti | 40% | 8% | 19% | 94% | 23% | 77% |
| ditulis ulang | 40% | 0% | 0% | 0% | 12% | 66% |
<!-- akhir -->

| Kolom | Arti |
|---|---|
| Dari sumber | Bagian yang memang berasal dari sumber |
| Dilaporkan | Angka "sama persis" di laporan |
| Tertangkap | Dari kata yang berasal dari sumber, berapa yang ditandai |
| Tepat | Dari kata yang ditandai, berapa yang memang dari sumber |
| Tiga kata, Kosakata | Dua ukuran lainnya |

Yang bisa dibaca dari tabel itu:

- Menukar urutan kalimat hampir tidak berpengaruh. Yang lolos hanya kalimat yang lebih pendek dari 8 kata.
- Mengganti 3 dari 10 kata sudah membuat sebagian besar salinan lolos dari ukuran "sama persis".
- **Tulisan yang ditulis ulang tidak tertangkap sama sekali.** Angka tiga katanya pun lebih rendah daripada dokumen yang
  tidak menyalin apa-apa.
- Kosakata tetap tinggi pada dokumen yang tidak menyalin, karena topiknya sama. Jangan dipakai sebagai tanda menyalin.

Panjang potongan terpendek menentukan keseimbangannya:

<!-- hasil:panjang -->
| Potongan terpendek | Tanpa salinan, dilaporkan | 1 dari 10 kata diganti, tertangkap | Tepat |
|---|---|---|---|
| 5 kata | 9,3% | 82% | 85% |
| 8 kata | 0,5% | 73% | 99% |
| 12 kata | 0,0% | 58% | 100% |
| 20 kata | 0,0% | 35% | 100% |
<!-- akhir -->

Nilai bawaan 8 kata dipilih karena yang salah ditandai sudah sedikit, sementara kalimat yang diubah ringan masih
terlihat.

> Kalimatnya disusun mesin dari daftar potongan yang terbatas, sehingga dua dokumen yang tidak menyalin lebih mirip
> daripada dua tulisan orang sungguhan. "Ditulis ulang" juga hanya tiruan kasar: 6 dari 10 kata diganti dan paruh
> kalimatnya dibalik. Pakai angka ini untuk memahami perilaku tiap ukuran, bukan sebagai janji ketepatan pada tulisan
> Anda.

## Memeriksa sitasi

1. Daftar pustaka dicari dari judulnya, misalnya "Daftar Pustaka", "Referensi", atau "References", yang ditulis di baris
   sendiri. Yang dipakai adalah judul terakhir.
2. Tiap butir dibaca: nomor, nama belakang penulis pertama dan kedua, tahun, judul, dan sumbernya.
3. Sitasi dikumpulkan dari teks di luar daftar pustaka. Gaya APA mengenali "(Santoso & Dewi, 2020; Lestari, 2018)" dan
   "Santoso dkk. (2020)". Gaya nomor mengenali `[1]`, `[2, 4]`, dan `[5]–[8]`.
4. Keduanya dicocokkan menurut nama dan tahun, atau menurut nomor. Bila namanya ada tetapi tahunnya berbeda, atau
   ejaannya hampir sama, laporannya menyebutkan itu.

Ketepatannya diukur dengan menanam kesalahan. Tiap dokumen berisi 20 rujukan: tiga tidak masuk daftar, tiga tidak pernah
disitasi, dan tiga tidak punya sumber. Angkanya jumlah dari 20 dokumen per gaya.

<!-- hasil:sitasi -->
| Gaya | Masalah | Ditanam | Ditemukan | Salah lapor |
|---|---|---|---|---|
| APA | tanpa pasangan | 60 | 60 | 20 |
| APA | tidak disitasi | 60 | 60 | 0 |
| APA | tidak lengkap | 60 | 45 | 0 |
| Nomor | tanpa pasangan | 60 | 60 | 0 |
| Nomor | tidak disitasi | 60 | 60 | 0 |
| Nomor | tidak lengkap | 60 | 60 | 0 |
<!-- akhir -->

Yang salah pada gaya APA berasal dari kasus yang sengaja dibuat sulit:

- "(Makassar, 2019)" yang berarti tempat dan tahun terbaca sebagai sitasi.
- Judul yang memuat titik, misalnya "Judul. Bagian kedua", terbaca sebagai judul dan sumber, sehingga sumber yang
  kosong tidak dilaporkan.

Gaya nomor sempurna di sini karena datanya rapi. Daftar pustaka sungguhan lebih beragam, dan hasilnya akan lebih rendah.

**Pemeriksa ini tidak tahu apakah sebuah rujukan benar-benar ada.** Tidak ada yang dicari ke internet.

## Statistik gaya tulis

| Ukuran | Cara menghitung |
|---|---|
| Kata per kalimat | Rata-rata, nilai tengah, dan simpangan baku. Singkatan seperti "dkk." dan "Prof." tidak mengakhiri kalimat. |
| Keragaman kata | MATTR: kata berbeda dibagi 50, dirata-ratakan dari setiap jendela 50 kata (Covington dan McFall, 2010). Tidak bergantung pada panjang tulisan. |
| LIX | Kata per kalimat ditambah persentase kata yang lebih dari 6 huruf (Björnsson, 1983). |
| Kata dan rangkaian tersering | Dihitung langsung, tanpa kata umum. |

LIX dipakai karena tidak membutuhkan hitungan suku kata, sehingga tidak terikat pada bahasa Inggris seperti rumus Flesch.
Namun kategori "mudah" dan "sulit" yang biasa menyertainya dibuat untuk bahasa lain. Kata berimbuhan bahasa Indonesia
panjang-panjang, jadi angkanya cenderung lebih tinggi. Pakai LIX untuk membandingkan dua draf Anda sendiri, bukan untuk
menilai satu tulisan.

Daftar pustaka tidak ikut dihitung.

## Mengapa tidak ada pendeteksi tulisan AI

Edisi ini sengaja tidak menyediakannya, dan statistik di atas tidak boleh dipakai sebagai gantinya.

- **Sering salah tuduh.** Liang dkk. (2023) menguji tujuh pendeteksi pada karangan TOEFL yang ditulis orang. Rata-rata
  61% di antaranya dituduh buatan AI. Penulis yang bukan penutur asli paling dirugikan.
- **Tidak andal.** Weber-Wulff dkk. (2023) menguji 14 alat dan menyimpulkan bahwa semuanya tidak akurat dan tidak andal.
  Tulisan mesin sering lolos, apalagi setelah disunting atau diterjemahkan.
- **Tidak bisa dibantah.** Potongan yang sama bisa ditunjukkan berdampingan dengan sumbernya. Tebakan "80% AI" tidak
  punya sumber yang bisa diperiksa, padahal akibatnya bagi yang dituduh bisa berat.

Bila asal sebuah tulisan diragukan, riwayat draf, catatan, dan percakapan dengan penulisnya jauh lebih berguna.

## Batasan

- Hanya membandingkan dokumen yang Anda simpan sendiri. Tidak ada pencarian ke internet atau ke dokumen pengguna lain.
- Parafrase, terjemahan, gambar, tabel, dan rumus tidak dibandingkan.
- Huruf yang mirip tetapi berbeda (misalnya "а" Kiril) dianggap berbeda.
- Kata yang dipotong tanda hubung di akhir baris terbaca sebagai dua kata. Ini sering terjadi pada teks dari PDF.
- Bahasa yang tidak memisahkan kata dengan spasi, seperti Jepang dan Thai, tidak didukung.
- Kutipan dengan tanda petik tunggal tidak dikenali.
- Yang ditampilkan paling banyak 500 potongan terpanjang per pembanding. Persentasenya tetap dihitung dari semua potongan.
- Pemeriksa sitasi membaca paling banyak 1.000 butir daftar pustaka, dan menampilkan paling banyak 500 sitasi serta 500
  butir. Jumlahnya tetap dihitung dari semua yang terbaca.

## Teks yang sengaja dibuat berat

Lama setiap analisis sebanding dengan panjang teksnya. Regex-nya tidak punya dua cara untuk mencocokkan huruf yang sama,
pelebaran potongan berhenti bila sudah lama melewati bagian yang sudah tercatat, dan jumlah letak per sidik dibatasi.
`test_beban.py` menjalankan 28 teks berat masing-masing 200.000 huruf, seperti satu kata yang diulang, tanda kurung yang
tidak pernah ditutup, dan rentang `[1-999]` yang berderet.

Selain itu, setiap laporan berjalan di proses terpisah yang dimatikan setelah `ANALYSIS_SECONDS`.

## Mencoba sendiri

```bash
PYTHONPATH=backend python -m evaluasi            # mencetak ketiga tabel
PYTHONPATH=backend python -m evaluasi --tulis    # memperbarui dokumen ini
```

Pengujian gagal bila tabel di sini tidak lagi sama dengan hasil kodenya. Untuk menambah perlakuan, tulis fungsinya di
`evaluasi/salinan.py` lalu daftarkan di `PERLAKUAN`.

## Rujukan

- Björnsson, C. H. (1983). Readability of newspapers in 11 languages. *Reading Research Quarterly, 18*(4), 480–497.
  https://doi.org/10.2307/747382
- Broder, A. Z. (1997). On the resemblance and containment of documents. *Compression and Complexity of SEQUENCES 1997*,
  21–29. https://doi.org/10.1109/SEQUEN.1997.666900
- Covington, M. A., & McFall, J. D. (2010). Cutting the Gordian knot: The moving-average type–token ratio (MATTR).
  *Journal of Quantitative Linguistics, 17*(2), 94–100. https://doi.org/10.1080/09296171003643098
- Karp, R. M., & Rabin, M. O. (1987). Efficient randomized pattern-matching algorithms. *IBM Journal of Research and
  Development, 31*(2), 249–260. https://doi.org/10.1147/rd.312.0249
- Liang, W., Yuksekgonul, M., Mao, Y., Wu, E., & Zou, J. (2023). GPT detectors are biased against non-native English
  writers. *Patterns, 4*(7), 100779. https://doi.org/10.1016/j.patter.2023.100779
- Salton, G., & Buckley, C. (1988). Term-weighting approaches in automatic text retrieval. *Information Processing &
  Management, 24*(5), 513–523. https://doi.org/10.1016/0306-4573(88)90021-0
- Schleimer, S., Wilkerson, D. S., & Aiken, A. (2003). Winnowing: Local algorithms for document fingerprinting.
  *Proceedings of the 2003 ACM SIGMOD International Conference on Management of Data*, 76–85.
  https://doi.org/10.1145/872757.872770
- Weber-Wulff, D., Anohina-Naumeca, A., Bjelobaba, S., Foltýnek, T., Guerrero-Dib, J., Popoola, O., Šigut, P., &
  Waddington, L. (2023). Testing of detection tools for AI-generated text. *International Journal for Educational
  Integrity, 19*, 26. https://doi.org/10.1007/s40979-023-00146-z
