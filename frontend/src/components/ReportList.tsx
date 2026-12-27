import { dateTime, KIND } from '../lib/format'
import type { Report } from '../lib/types'
import { Empty, StatusLabel } from './ui'

export function ReportList({ reports, empty }: { reports: Report[]; empty: string }) {
  if (reports.length === 0) return <Empty>{empty}</Empty>
  return (
    <ul className="divide-y divide-line">
      {reports.map((report) => (
        <li key={report.id}>
          <a href={`#/laporan/${report.id}`} className="flex flex-wrap items-center justify-between gap-x-4 gap-y-1 rounded-lg px-2 py-3 hover:bg-indigo-50">
            <span className="min-w-0 flex-1 basis-48">
              <span className="block font-medium wrap-anywhere">{report.title.replace(`${KIND[report.kind]}: `, '')}</span>
              <span className="block text-sm text-slate-500">{KIND[report.kind]} · {dateTime(report.created_at)}</span>
            </span>
            {report.status === 'done'
              ? <span className="text-sm font-medium text-slate-700">{report.score}</span>
              : <StatusLabel status={report.status} />}
          </a>
        </li>
      ))}
    </ul>
  )
}
