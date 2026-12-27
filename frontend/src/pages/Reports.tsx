import { useCallback, useState } from 'react'
import { ReportList } from '../components/ReportList'
import { Button, Card, Notice, Select } from '../components/ui'
import { api } from '../lib/api'
import { KIND } from '../lib/format'
import { useAction, useData } from '../lib/hooks'
import type { Kind, Report } from '../lib/types'

const PAGE = 20

function List({ kind }: { kind?: Kind }) {
  const { data, error } = useData(useCallback(() => api.reports({ kind, limit: PAGE }), [kind]), 3000)
  const [older, setOlder] = useState<Report[]>([])
  const [finished, setFinished] = useState(false)
  const action = useAction()
  if (!data) return <Notice>{error}</Notice>

  const known = new Set(data.map((report) => report.id))
  const reports = [...data, ...older.filter((report) => !known.has(report.id))]
  const loadOlder = () => action.run(async () => {
    const next = await api.reports({ kind, limit: PAGE, before: reports.at(-1)?.id })
    setOlder((list) => [...list, ...next])
    setFinished(next.length < PAGE)
  })
  return (
    <>
      <Notice>{error || action.error}</Notice>
      <ReportList reports={reports} empty="Belum ada laporan." />
      {data.length === PAGE && !finished && (
        <Button variant="quiet" className="mt-3 w-full" disabled={action.busy} onClick={loadOlder}>Tampilkan yang lebih lama</Button>
      )}
    </>
  )
}

export function Reports() {
  const [kind, setKind] = useState<Kind>()
  return (
    <Card title="Laporan">
      <div className="mb-3 max-w-60">
        <Select label="Jenis" value={kind ?? ''} onChange={(e) => setKind((e.target.value || undefined) as Kind | undefined)}>
          <option value="">Semua</option>
          {Object.entries(KIND).map(([id, label]) => <option key={id} value={id}>{label}</option>)}
        </Select>
      </div>
      <List key={kind} kind={kind} />
    </Card>
  )
}
