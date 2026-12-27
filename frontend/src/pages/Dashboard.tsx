import { useCallback } from 'react'
import { ReportList } from '../components/ReportList'
import { Card, LinkButton, Meter, Notice } from '../components/ui'
import { api } from '../lib/api'
import { number } from '../lib/format'
import { useData } from '../lib/hooks'

const ACTIONS = [
  { href: '#/dokumen', title: 'Tambah dokumen', text: 'Tempel teks atau unggah .txt dan .md.' },
  { href: '#/bandingkan', title: 'Bandingkan', text: 'Cari potongan yang sama di antara dokumen Anda.' },
  { href: '#/sitasi', title: 'Periksa sitasi', text: 'Cocokkan sitasi dengan daftar pustaka.' },
]

export function Dashboard() {
  const { data, error } = useData(api.overview)
  const reports = useData(useCallback(() => api.reports({ limit: 5 }), []), 3000)
  if (!data) return <Notice>{error}</Notice>
  return (
    <>
      <div className="grid gap-4 sm:grid-cols-3">
        {ACTIONS.map((action) => (
          <a key={action.href} href={action.href} className="rounded-xl border border-line bg-white p-4 shadow-sm hover:border-brand">
            <span className="block font-semibold text-brand">{action.title}</span>
            <span className="text-sm text-slate-600">{action.text}</span>
          </a>
        ))}
      </div>
      <div className="grid gap-5 sm:grid-cols-2">
        <Card title="Koleksi">
          <Meter label="Dokumen tersimpan" value={data.documents} max={data.limits.documents} />
          <p className="mt-2 text-sm text-slate-600">
            {data.documents} dari {data.limits.documents} dokumen · {number(data.words)} kata · {data.folders} folder
          </p>
        </Card>
        <Card title="Laporan tersimpan">
          <Meter label="Laporan tersimpan" value={data.reports} max={data.limits.reports} />
          <p className="mt-2 text-sm text-slate-600">{data.reports} dari {data.limits.reports} laporan</p>
        </Card>
      </div>
      <Card title="Laporan terakhir" action={<LinkButton href="#/laporan">Lihat semua</LinkButton>}>
        <Notice>{reports.error}</Notice>
        {reports.data && <ReportList reports={reports.data} empty="Belum ada laporan. Mulai dengan menambah dokumen." />}
      </Card>
    </>
  )
}
