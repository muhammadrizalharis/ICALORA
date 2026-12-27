import { useCallback, useEffect, useState } from 'react'
import { CitationsReport } from '../components/CitationsReport'
import { CompareReport } from '../components/CompareReport'
import { StyleReport } from '../components/StyleReport'
import { Card, ConfirmButton, Empty, LinkButton, Notice, StatusLabel } from '../components/ui'
import { api } from '../lib/api'
import { dateTime } from '../lib/format'
import { useAction, useData } from '../lib/hooks'
import type { ReportDetail } from '../lib/types'

function Result({ report }: { report: ReportDetail }) {
  if (!report.result) return null
  if (report.kind === 'compare') return <CompareReport report={report} result={report.result} />
  if (report.kind === 'citations') return <CitationsReport result={report.result} />
  if ('lix' in report.result) return <StyleReport result={report.result} />
  return <Card><Empty>Tidak ada kata di luar daftar pustaka, jadi tidak ada yang bisa dihitung.</Empty></Card>
}

export function ReportView({ id }: { id: number }) {
  const [waiting, setWaiting] = useState(true)
  const { data, error } = useData(useCallback(() => api.report(id), [id]), waiting ? 700 : undefined)
  const action = useAction()
  const finished = data?.status === 'done' || data?.status === 'failed'
  useEffect(() => setWaiting(!finished && !error), [finished, error])
  if (!data) return <Notice>{error}</Notice>

  const remove = () => action.run(async () => {
    await api.deleteReport(id)
    location.hash = '/laporan'
  })
  return (
    <>
      <div className="flex flex-wrap items-center gap-2">
        <LinkButton href="#/laporan">← Semua laporan</LinkButton>
        {data.status === 'done' && (
          <>
            <LinkButton href={api.downloadUrl(id, 'html')} download>Unduh HTML</LinkButton>
            <LinkButton href={api.downloadUrl(id, 'md')} download>Unduh Markdown</LinkButton>
          </>
        )}
        <ConfirmButton label="Hapus laporan" warning="Dokumennya tetap ada." busy={action.busy} onConfirm={remove} />
      </div>
      <Notice>{action.error || error}</Notice>
      <div>
        <h1 className="text-xl font-bold wrap-anywhere">{data.title}</h1>
        <p className="text-sm text-slate-600">{dateTime(data.created_at)} · <StatusLabel status={data.status} /></p>
      </div>
      <Notice>{data.error}</Notice>
      {!finished && <Card><div role="status"><Empty>Sedang dikerjakan. Halaman ini memperbarui diri sendiri.</Empty></div></Card>}
      <Result report={data} />
    </>
  )
}
