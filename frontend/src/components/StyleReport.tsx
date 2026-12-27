import type { ReactNode } from 'react'
import { number, percent } from '../lib/format'
import type { StyleResult } from '../lib/types'
import { Card, Empty, Notice, Stat } from './ui'

function Bars({ rows }: { rows: [label: ReactNode, count: number][] }) {
  const top = Math.max(1, ...rows.map(([, count]) => count))
  return (
    <ul className="grid gap-2 text-sm">
      {rows.map(([label, count], i) => (
        <li key={i} className="grid grid-cols-[minmax(0,1fr)_minmax(0,1.5fr)_2.5rem] items-center gap-2">
          <span className="wrap-anywhere">{label}</span>
          <svg aria-hidden="true" viewBox="0 0 100 8" preserveAspectRatio="none" className="h-2.5 w-full fill-brand">
            <rect width="100" height="8" rx="2" className="fill-line" />
            <rect width={(100 * count) / top} height="8" rx="2" />
          </svg>
          <span className="text-right text-slate-600">{number(count)}</span>
        </li>
      ))}
    </ul>
  )
}

export function StyleReport({ result }: { result: StyleResult }) {
  return (
    <>
      <Notice tone="info">
        Angka ini menggambarkan tulisan, bukan menilai mutunya. ICALORA tidak menebak apakah tulisan dibuat orang atau mesin,
        karena tebakan seperti itu sering salah tuduh.
      </Notice>
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <Stat label="Panjang" value={`${number(result.words)} kata`} note={`${number(result.sentences)} kalimat, ${number(result.paragraphs)} paragraf, sekitar ${number(result.minutes)} menit dibaca`} />
        <Stat label="Kata per kalimat" value={number(result.sentence_mean)} note={`Nilai tengah ${number(result.sentence_median)}, simpangan ${number(result.sentence_spread)}`} />
        <Stat label="Keragaman kata" value={number(result.variety, 2)} note={`MATTR: 0–1 per 50 kata. ${number(result.different_words)} kata berbeda, ${percent(result.once)} muncul sekali`} />
        <Stat label="LIX" value={number(result.lix)} note={`${percent(result.long_words)} kata lebih dari 6 huruf. Makin tinggi, makin berat dibaca`} />
      </div>
      <div className="grid grid-cols-1 items-start gap-5 md:grid-cols-2">
        <div className="grid min-w-0 grid-cols-1 gap-5">
          <Card title="Panjang kalimat">
            <Bars rows={result.sentence_groups.map(([label, count]) => [`${label} kata`, count])} />
          </Card>
          <Card title="Kalimat terpanjang">
            <ol className="grid gap-3 text-sm">
              {result.longest_sentences.map(([count, text], i) => (
                <li key={i}><b className="font-semibold text-brand">{count} kata.</b> <span className="wrap-anywhere">{text}</span></li>
              ))}
            </ol>
          </Card>
        </div>
        <div className="grid min-w-0 grid-cols-1 gap-5">
          <Card title="Kata tersering">
            {result.top_words.length === 0 ? <Empty>Tidak ada yang muncul lebih dari sekali.</Empty> : <Bars rows={result.top_words} />}
            <p className="mt-3 text-xs text-slate-500">Kata umum seperti “yang” dan “the” tidak ditampilkan.</p>
          </Card>
          <Card title="Rangkaian tiga kata yang berulang">
            {result.phrases.length === 0 ? <Empty>Tidak ada yang muncul tiga kali atau lebih.</Empty> : <Bars rows={result.phrases} />}
          </Card>
        </div>
      </div>
    </>
  )
}
