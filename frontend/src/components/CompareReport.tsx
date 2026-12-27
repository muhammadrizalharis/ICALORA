import { useState } from 'react'
import { number, percent } from '../lib/format'
import type { CompareResult, ReportDetail } from '../lib/types'
import { SideBySide } from './SideBySide'
import { Card, Meter, Notice, Stat } from './ui'

export function CompareReport({ report, result }: { report: ReportDetail & { kind: 'compare' }; result: CompareResult }) {
  const [open, setOpen] = useState(0)
  const [target, ...others] = report.documents
  const pair = result.pairs[open]!
  const skipped = result.quoted_words + result.reference_words
  return (
    <>
      <Notice tone="info">
        Angka kemiripan bukan bukti plagiarisme. Kalimat umum, judul lembaga, atau kutipan yang sah juga bisa sama. Bacalah
        potongannya sebelum mengambil kesimpulan.
      </Notice>
      <div className="grid gap-4 sm:grid-cols-3">
        <Stat label="Sama persis" value={percent(result.percent)} note={`${number(result.same_words)} dari ${number(result.counted_words)} kata yang dihitung`} />
        <Stat label="Tidak ikut dihitung" value={`${number(skipped)} kata`} note={`${number(result.quoted_words)} di dalam kutipan, ${number(result.reference_words)} di daftar pustaka`} />
        <Stat label="Potongan terpendek" value={`${report.options.min_words} kata`} note="Yang lebih pendek tidak dilaporkan" />
      </div>
      <Card title="Pembanding">
        <ul className="grid grid-cols-1 gap-2">
          {result.pairs.map((item, i) => (
            <li key={i}>
              <button
                type="button"
                aria-pressed={open === i}
                onClick={() => setOpen(i)}
                className="grid w-full cursor-pointer grid-cols-1 gap-2 rounded-lg border border-line p-3 text-left hover:bg-indigo-50 aria-pressed:border-brand aria-pressed:bg-indigo-50"
              >
                <span className="flex justify-between gap-3">
                  <span className="min-w-0 font-medium wrap-anywhere">{others[i]!.title}</span>
                  <span className="shrink-0 font-semibold text-brand">{percent(item.percent)}</span>
                </span>
                <Meter label={`Sama persis dengan ${others[i]!.title}`} value={item.percent} max={100} />
              </button>
            </li>
          ))}
        </ul>
      </Card>
      <Card title={`Dibandingkan dengan ${others[open]!.title}`}>
        <dl className="mb-4 grid gap-x-6 gap-y-2 text-sm sm:grid-cols-2">
          {[
            ['Bagian dokumen yang diperiksa yang sama persis', pair.percent],
            ['Bagian pembanding yang sama persis', pair.other_percent],
            ['Rangkaian tiga kata yang sama', pair.shingles],
            ['Kemiripan kosakata (TF-IDF)', pair.vocabulary],
          ].map(([label, value]) => (
            <div key={label} className="flex justify-between gap-3 border-b border-line pb-1">
              <dt className="text-slate-600">{label}</dt>
              <dd className="shrink-0 font-medium">{percent(value as number)}</dd>
            </div>
          ))}
        </dl>
        <SideBySide key={open} report={report.id} pair={open} titles={[target!.title, others[open]!.title]} />
        {pair.passage_count > 500 && <p className="mt-2 text-xs text-slate-500">Yang ditandai hanya 500 potongan terpanjang.</p>}
      </Card>
      <Card title="Cara menghitungnya">
        <ul className="grid list-disc gap-1 pl-5 text-sm text-slate-700">
          <li><b>Sama persis:</b> kata yang berada di dalam rangkaian paling sedikit {report.options.min_words} kata yang juga ada di pembanding, dibagi semua kata yang dihitung. Huruf besar dan tanda baca diabaikan.</li>
          <li><b>Rangkaian tiga kata:</b> bagian dari semua rangkaian tiga kata di dokumen ini yang juga ada di pembanding. Masih terbaca walau beberapa kata diganti.</li>
          <li><b>Kosakata:</b> seberapa mirip kata yang dipakai. Dua tulisan dengan topik sama bisa tinggi tanpa ada yang menyalin.</li>
        </ul>
      </Card>
    </>
  )
}
