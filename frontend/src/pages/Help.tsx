import { Card } from '../components/ui'

const QUESTIONS = [
  {
    q: 'Berapa persen yang masih boleh?',
    a: 'Tidak ada angka yang berlaku umum. Angka itu hanya menunjukkan berapa banyak kata yang sama. Dua persen bisa berupa satu paragraf yang disalin tanpa sumber, dan tiga puluh persen bisa seluruhnya kutipan sah. Ikuti aturan kampus Anda dan baca potongannya.',
  },
  {
    q: 'Dibandingkan dengan apa saja?',
    a: 'Hanya dengan dokumen yang Anda simpan sendiri di sini. Tidak ada pencarian ke internet atau ke dokumen orang lain.',
  },
  {
    q: 'Apakah parafrase ikut ditemukan?',
    a: 'Tidak. Yang ditemukan adalah rangkaian kata yang sama persis. Bila hampir semua kata diganti, hasilnya bisa nol walau idenya sama.',
  },
  {
    q: 'Kenapa tidak ada pendeteksi tulisan AI?',
    a: 'Karena sering salah tuduh, terutama pada orang yang menulis bukan dalam bahasa ibunya. Hasilnya juga tidak bisa dibuktikan atau dibantah. Penjelasan lengkapnya ada di dokumen METODE.',
  },
  {
    q: 'Apakah orang lain bisa membaca dokumen saya?',
    a: 'Tidak lewat aplikasi ini, termasuk admin. Admin hanya melihat jumlah dan ukurannya. Orang yang mengelola komputer tempat aplikasi ini berjalan tetap bisa membuka basis datanya.',
  },
  {
    q: 'Kenapa hanya .txt dan .md?',
    a: 'Supaya yang disimpan benar-benar teks. Dari Word, pilih Simpan Sebagai, Teks Biasa, UTF-8, atau tempel isinya langsung.',
  },
  {
    q: 'Kenapa isi dokumen tidak bisa disunting?',
    a: 'Laporan menunjuk letak huruf di dalam dokumen. Simpan versi baru sebagai dokumen baru, lalu bandingkan dengan versi lamanya.',
  },
]

export function Help() {
  return (
    <Card title="Pertanyaan umum">
      {QUESTIONS.map(({ q, a }) => (
        <details key={q} className="border-t border-line py-3">
          <summary className="cursor-pointer font-medium">{q}</summary>
          <p className="mt-2 text-slate-600">{a}</p>
        </details>
      ))}
    </Card>
  )
}
