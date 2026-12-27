import { useCallback, useRef, useState, type RefObject } from 'react'
import { api } from '../lib/api'
import { step } from '../lib/format'
import { useData } from '../lib/hooks'
import type { Piece } from '../lib/types'
import { Button, Empty, Notice } from './ui'

interface PanelProps {
  title: string
  pieces: Piece[]
  active: number | null
  onPick: (match: number) => void
  ref: RefObject<HTMLDivElement | null>
}

function Panel({ title, pieces, active, onPick, ref }: PanelProps) {
  return (
    <section className="min-w-0" aria-label={title}>
      <h3 className="mb-1 text-sm font-semibold wrap-anywhere text-slate-600">{title}</h3>
      <div
        ref={ref}
        tabIndex={0}
        role="group"
        aria-label={`Teks ${title}`}
        className="relative max-h-[60vh] overflow-auto rounded-lg border border-line bg-white p-4 text-sm leading-relaxed wrap-anywhere whitespace-pre-wrap"
      >
        {pieces.map((piece, i) => {
          if (piece.skipped) return <span key={i} className="text-slate-500 italic" title="Tidak ikut dihitung">{piece.text}</span>
          if (piece.match === null) return piece.text
          return (
            <mark
              key={i}
              data-match={piece.match}
              data-active={piece.match === active || undefined}
              onClick={() => onPick(piece.match!)}
              className="cursor-pointer rounded bg-amber-100 px-0.5 text-inherit data-active:bg-amber-300"
            >
              <b className="mr-1 text-xs text-amber-900 select-none">{piece.match}</b>
              {piece.text}
            </mark>
          )
        })}
      </div>
    </section>
  )
}

export function SideBySide({ report, pair, titles }: { report: number; pair: number; titles: [string, string] }) {
  const { data, error } = useData(useCallback(() => api.pair(report, pair), [report, pair]))
  const [active, setActive] = useState<number | null>(null)
  const left = useRef<HTMLDivElement>(null)
  const right = useRef<HTMLDivElement>(null)
  if (!data) return error ? <Notice>{error}</Notice> : <Empty>Memuat teks…</Empty>

  // Potongan yang berada di dalam potongan lain tidak punya tanda sendiri di sisi pembanding.
  const shown = [...new Set(data.left.flatMap((piece) => piece.match ?? []))]
  if (shown.length === 0) return <Empty>Tidak ada potongan yang sama persis. Ini belum tentu berarti tidak ada kemiripan.</Empty>

  function pick(match: number) {
    setActive(match)
    for (const { current: panel } of [left, right]) {
      const mark = panel?.querySelector<HTMLElement>(`[data-match="${match}"]`)
      if (panel && mark) panel.scrollTo({ top: mark.offsetTop - panel.clientHeight / 3, behavior: 'smooth' })
    }
  }
  const index = active === null ? null : shown.indexOf(active) + 1
  const move = (by: 1 | -1) => pick(shown[step(index, by, shown.length) - 1]!)

  return (
    <div className="grid grid-cols-1 gap-3">
      <div className="flex flex-wrap items-center gap-2 text-sm">
        <Button variant="quiet" onClick={() => move(-1)}>Sebelumnya</Button>
        <Button variant="quiet" onClick={() => move(1)}>Berikutnya</Button>
        <span role="status">{index === null ? `${shown.length} potongan` : `Potongan ${index} dari ${shown.length}`}</span>
      </div>
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        <Panel title={titles[0]} pieces={data.left} active={active} onPick={pick} ref={left} />
        <Panel title={titles[1]} pieces={data.right} active={active} onPick={pick} ref={right} />
      </div>
      <p className="text-xs text-slate-500">Kuning: sama persis. Miring abu-abu: tidak ikut dihitung. Klik potongan untuk mencari pasangannya.</p>
    </div>
  )
}
