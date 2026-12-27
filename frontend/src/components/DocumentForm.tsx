import { useState, type FormEvent } from 'react'
import { api } from '../lib/api'
import { useAction } from '../lib/hooks'
import type { Folder } from '../lib/types'
import { Button, Card, FIELD, Input, Notice, Select } from './ui'

const TABS = [{ id: 'paste', label: 'Tempel teks' }, { id: 'upload', label: 'Unggah berkas' }] as const

export function DocumentForm({ folders, limitKb, onAdded }: { folders: Folder[]; limitKb: number; onAdded: () => void }) {
  const [tab, setTab] = useState<(typeof TABS)[number]['id']>('paste')
  const [saved, setSaved] = useState('')
  const { busy, error, run } = useAction()

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const element = event.currentTarget
    const form = new FormData(element)
    const folder = Number(form.get('folder')) || null
    setSaved('')
    const done = await run(async () => {
      if (tab === 'paste') {
        const { title } = await api.paste(String(form.get('title')), String(form.get('body')), folder)
        setSaved(`“${title}” disimpan.`)
        return
      }
      const files = form.getAll('files') as File[]
      for (const [i, file] of files.entries()) {
        await api.upload(file, folder).catch((e: Error) => {
          throw new Error(`${file.name}: ${e.message}${i > 0 ? ` (${i} berkas sebelumnya sudah disimpan.)` : ''}`)
        })
      }
      setSaved(`${files.length} berkas disimpan.`)
    })
    if (done) element.reset()
    onAdded()
  }

  return (
    <Card title="Tambah dokumen">
      <div role="group" aria-label="Cara menambah" className="mb-3 flex gap-1 rounded-lg bg-paper p-1">
        {TABS.map(({ id, label }) => (
          <button
            key={id}
            type="button"
            aria-pressed={tab === id}
            onClick={() => setTab(id)}
            className="flex-1 cursor-pointer rounded-md px-2 py-1.5 text-sm text-slate-600 aria-pressed:bg-white aria-pressed:font-semibold aria-pressed:text-brand aria-pressed:shadow-sm"
          >
            {label}
          </button>
        ))}
      </div>
      <form className="grid grid-cols-1 gap-3" onSubmit={submit}>
        {tab === 'paste' ? (
          <>
            <Input label="Judul" name="title" maxLength={120} required />
            <label className="grid grid-cols-1 gap-1 text-sm text-slate-600">
              Isi
              <textarea name="body" rows={8} className={FIELD} required />
            </label>
          </>
        ) : (
          <Input
            label="Berkas .txt atau .md"
            name="files"
            type="file"
            accept=".txt,.md"
            hint={`UTF-8, paling besar ${limitKb} KB per berkas. Nama berkas menjadi judul.`}
            multiple
            required
          />
        )}
        <Select label="Folder" name="folder">
          <option value="">Tanpa folder</option>
          {folders.map((folder) => <option key={folder.id} value={folder.id}>{folder.name}</option>)}
        </Select>
        <Notice>{error}</Notice>
        <Notice tone="success">{saved}</Notice>
        <Button type="submit" disabled={busy}>{busy ? 'Menyimpan…' : 'Simpan dokumen'}</Button>
      </form>
    </Card>
  )
}
