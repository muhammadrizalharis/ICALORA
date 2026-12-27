import { useCallback, useState, type FormEvent } from 'react'
import { Button, Card, ConfirmButton, Input, LinkButton, Notice, Select } from '../components/ui'
import { api } from '../lib/api'
import { dateTime, number, size } from '../lib/format'
import { useAction, useData } from '../lib/hooks'
import type { Report } from '../lib/types'

export function DocumentView({ id }: { id: number }) {
  const { data, error, reload } = useData(useCallback(() => api.document(id), [id]))
  const folders = useData(api.folders)
  const [saved, setSaved] = useState(false)
  const action = useAction()
  if (!data || !folders.data) return <Notice>{error || folders.error}</Notice>

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    setSaved(await action.run(async () => {
      await api.updateDocument(id, String(form.get('title')), Number(form.get('folder')) || null)
      await reload()
    }))
  }
  const start = (create: () => Promise<Report>) => action.run(async () => {
    location.hash = `/laporan/${(await create()).id}`
  })
  const remove = () => action.run(async () => {
    await api.deleteDocument(id)
    location.hash = '/dokumen'
  })

  return (
    <>
      <div><LinkButton href="#/dokumen">← Semua dokumen</LinkButton></div>
      <h1 className="text-xl font-bold wrap-anywhere">{data.title}</h1>
      <Notice>{action.error}</Notice>
      <div className="flex flex-wrap items-center gap-2">
        <Button disabled={action.busy} onClick={() => start(() => api.style(id))}>Hitung gaya tulis</Button>
        <Button disabled={action.busy} onClick={() => start(() => api.citations(id, 'auto'))}>Periksa sitasi</Button>
        <LinkButton href={`#/bandingkan/${id}`}>Bandingkan</LinkButton>
        <ConfirmButton
          label="Hapus dokumen"
          warning={data.reports ? `${data.reports} laporan yang memakainya ikut terhapus.` : 'Tidak bisa dikembalikan.'}
          busy={action.busy}
          onConfirm={remove}
        />
      </div>
      <div className="grid grid-cols-1 items-start gap-5 md:grid-cols-[minmax(0,1fr)_18rem]">
        <Card title="Isi">
          <div tabIndex={0} role="group" aria-label="Isi dokumen" className="max-h-[70vh] overflow-auto text-sm leading-relaxed wrap-anywhere whitespace-pre-wrap">
            {data.body}
          </div>
        </Card>
        <Card title="Keterangan">
          <p className="mb-3 text-sm text-slate-600">
            {number(data.words)} kata · {size(data.bytes)}<br />Disimpan {dateTime(data.created_at)}
          </p>
          <form className="grid grid-cols-1 gap-3" onSubmit={submit} onChange={() => setSaved(false)}>
            <Input label="Judul" name="title" defaultValue={data.title} maxLength={120} required />
            <Select label="Folder" name="folder" defaultValue={data.folder_id ?? ''}>
              <option value="">Tanpa folder</option>
              {folders.data.map((folder) => <option key={folder.id} value={folder.id}>{folder.name}</option>)}
            </Select>
            <Notice tone="success">{saved && 'Perubahan disimpan.'}</Notice>
            <Button type="submit" variant="quiet" disabled={action.busy}>Simpan perubahan</Button>
          </form>
        </Card>
      </div>
    </>
  )
}
