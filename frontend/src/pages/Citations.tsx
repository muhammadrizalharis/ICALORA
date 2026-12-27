import { useCallback, useState, type FormEvent } from 'react'
import { DocumentSelect } from '../components/DocumentSelect'
import { ReportList } from '../components/ReportList'
import { Button, Card, Notice, Select } from '../components/ui'
import { api } from '../lib/api'
import { useAction, useData } from '../lib/hooks'

export function Citations() {
  const documents = useData(api.documents)
  const folders = useData(api.folders)
  const reports = useData(useCallback(() => api.reports({ kind: 'citations', limit: 10 }), []), 3000)
  const [target, setTarget] = useState<number | null>(null)
  const { busy, error, run } = useAction()

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const style = String(new FormData(event.currentTarget).get('style'))
    void run(async () => {
      if (target !== null) location.hash = `/laporan/${(await api.citations(target, style)).id}`
    })
  }

  return (
    <div className="grid grid-cols-1 items-start gap-5 md:grid-cols-2">
      <Card title="Periksa sitasi">
        <form className="grid grid-cols-1 gap-3" onSubmit={submit}>
          <DocumentSelect label="Dokumen" documents={documents.data ?? []} folders={folders.data ?? []} value={target} onChange={setTarget} />
          <Select label="Gaya sitasi" name="style">
            <option value="auto">Kenali sendiri</option>
            <option value="apa">APA: (Santoso, 2020)</option>
            <option value="number">Nomor: [1]</option>
          </Select>
          <Notice>{documents.error || error}</Notice>
          <Button type="submit" disabled={busy || target === null}>Periksa</Button>
        </form>
        <ul className="mt-4 grid list-disc gap-1 border-t border-line pt-3 pl-5 text-sm text-slate-600">
          <li>Judul daftar pustaka ditulis di baris sendiri, misalnya “Daftar Pustaka” atau “References”.</li>
          <li>Satu rujukan satu baris, atau dipisah baris kosong.</li>
          <li>Tidak ada yang dicari ke internet.</li>
        </ul>
      </Card>
      <Card title="Pemeriksaan sebelumnya">
        <Notice>{reports.error}</Notice>
        {reports.data && <ReportList reports={reports.data} empty="Belum ada." />}
      </Card>
    </div>
  )
}
