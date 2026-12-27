import { useState } from 'react'
import { number } from '../lib/format'
import type { CitationsResult } from '../lib/types'
import { Card, Checkbox, Empty, Notice, Stat } from './ui'

const CITATION = {
  ok: { label: 'Ada pasangannya', color: 'text-emerald-700' },
  missing: { label: 'Tanpa pasangan', color: 'text-rose-700' },
  ambiguous: { label: 'Lebih dari satu', color: 'text-amber-700' },
}

export function CitationsReport({ result }: { result: CitationsResult }) {
  const [problemsOnly, setProblemsOnly] = useState(true)
  const { totals } = result
  const citations = result.citations.filter((row) => !problemsOnly || row.status !== 'ok')
  const entries = result.entries
    .map((row, i) => ({ ...row, number: i + 1 }))
    .filter((row) => !problemsOnly || row.missing.length > 0 || row.cited === 0 || row.same_as !== null)
  return (
    <>
      <Notice tone="info">
        Yang diperiksa hanya kecocokan di dalam dokumen. Apakah sebuah rujukan benar-benar ada dan isinya sesuai tetap perlu
        Anda pastikan sendiri.
      </Notice>
      {!result.has_references && (
        <Notice>Daftar pustaka tidak ditemukan. Tulis judulnya di baris sendiri, misalnya “Daftar Pustaka”.</Notice>
      )}
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <Stat label="Sitasi di dalam teks" value={number(totals.citations)} note={`Gaya ${result.style === 'apa' ? 'APA (nama, tahun)' : 'nomor [1]'}`} />
        <Stat label="Tanpa pasangan" value={number(totals.unmatched)} note="Tidak ada di daftar pustaka" />
        <Stat label="Tidak disitasi" value={number(totals.uncited)} note={`Dari ${number(totals.entries)} butir daftar pustaka`} />
        <Stat label="Tidak lengkap" value={number(totals.incomplete)} note="Penulis, tahun, judul, atau sumbernya" />
      </div>
      <Checkbox label="Tampilkan yang bermasalah saja" checked={problemsOnly} onChange={(e) => setProblemsOnly(e.target.checked)} />
      <Card title="Sitasi di dalam teks">
        {citations.length === 0 && <Empty>{problemsOnly ? 'Tidak ada masalah.' : 'Tidak ada sitasi yang dikenali.'}</Empty>}
        <ul className="divide-y divide-line">
          {citations.map((row) => (
            <li key={row.label} className="grid gap-1 py-3 text-sm">
              <p className="flex flex-wrap justify-between gap-x-3">
                <b className="font-semibold wrap-anywhere">{row.label}{row.count > 1 && ` (${row.count} kali)`}</b>
                <span className={`font-medium ${CITATION[row.status].color}`}>{CITATION[row.status].label}</span>
              </p>
              {row.note && <p>{row.note}</p>}
              <p className="wrap-anywhere text-slate-500">…{row.around}…</p>
            </li>
          ))}
        </ul>
      </Card>
      <Card title="Daftar pustaka">
        {entries.length === 0 && <Empty>{problemsOnly ? 'Tidak ada masalah.' : 'Daftar pustaka kosong.'}</Empty>}
        <ul className="divide-y divide-line">
          {entries.map((row) => (
            <li key={row.number} className="grid gap-1 py-3 text-sm">
              <p className="wrap-anywhere">{row.text}</p>
              <p className="flex flex-wrap gap-x-4 font-medium">
                {row.cited > 0
                  ? <span className="text-emerald-700">Disitasi {row.cited} kali</span>
                  : <span className="text-amber-700">Tidak pernah disitasi</span>}
                {row.missing.length > 0 && <span className="text-rose-700">Belum ada: {row.missing.join(', ')}</span>}
                {row.same_as !== null && <span className="text-amber-700">Sama dengan butir {row.same_as}</span>}
              </p>
            </li>
          ))}
        </ul>
      </Card>
    </>
  )
}
