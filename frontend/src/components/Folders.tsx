import { useState, type FormEvent } from 'react'
import { api } from '../lib/api'
import { useAction } from '../lib/hooks'
import type { Folder } from '../lib/types'
import { Button, Card, ConfirmButton, Input, Notice } from './ui'

/** null: semua dokumen; 0: tanpa folder */
export type Selected = number | null

interface Props {
  folders: Folder[]
  counts: Map<number | null, number>
  selected: Selected
  onSelect: (folder: Selected) => void
  onChanged: () => Promise<unknown>
}

export function Folders({ folders, counts, selected, onSelect, onChanged }: Props) {
  const { busy, error, run } = useAction()
  const [renaming, setRenaming] = useState(false)
  const current = folders.find((folder) => folder.id === selected)
  const total = [...counts.values()].reduce((sum, n) => sum + n, 0)
  const rows: { id: Selected; name: string; count: number }[] = [
    { id: null, name: 'Semua dokumen', count: total },
    ...folders.map((folder) => ({ ...folder, count: counts.get(folder.id) ?? 0 })),
    { id: 0, name: 'Tanpa folder', count: counts.get(null) ?? 0 },
  ]

  function submit(event: FormEvent<HTMLFormElement>, save: (name: string) => Promise<unknown>) {
    event.preventDefault()
    const element = event.currentTarget
    const name = String(new FormData(element).get('name'))
    void run(async () => {
      await save(name)
      await onChanged()
      element.reset()
      setRenaming(false)
    })
  }

  return (
    <Card title="Folder">
      <ul className="grid gap-0.5">
        {rows.map((row) => (
          <li key={row.id}>
            <button
              type="button"
              aria-pressed={selected === row.id}
              onClick={() => { onSelect(row.id); setRenaming(false) }}
              className="flex w-full cursor-pointer justify-between gap-3 rounded-lg px-3 py-1.5 text-left text-sm hover:bg-indigo-50 aria-pressed:bg-indigo-100 aria-pressed:font-semibold aria-pressed:text-brand"
            >
              <span className="min-w-0 wrap-anywhere">{row.name}</span>
              <span className="text-slate-500">{row.count}</span>
            </button>
          </li>
        ))}
      </ul>
      <div className="mt-3 grid gap-3 border-t border-line pt-3">
        <Notice>{error}</Notice>
        {current && (
          <div className="flex flex-wrap gap-2">
            <Button variant="quiet" onClick={() => setRenaming(!renaming)}>Ganti nama</Button>
            <ConfirmButton
              key={current.id}
              label="Hapus folder"
              warning="Dokumennya tetap ada."
              busy={busy}
              onConfirm={() => void run(async () => {
                await api.deleteFolder(current.id)
                onSelect(null)
                await onChanged()
              })}
            />
          </div>
        )}
        {current && renaming ? (
          <form key={current.id} className="grid gap-2" onSubmit={(e) => submit(e, (name) => api.renameFolder(current.id, name))}>
            <Input label={`Nama baru untuk ${current.name}`} name="name" defaultValue={current.name} maxLength={120} autoFocus required />
            <Button type="submit" disabled={busy}>Simpan nama</Button>
          </form>
        ) : (
          <form className="grid grid-cols-1 gap-2" onSubmit={(e) => submit(e, api.createFolder)}>
            <Input label="Folder baru" name="name" maxLength={120} required />
            <Button type="submit" variant="quiet" disabled={busy}>Buat folder</Button>
          </form>
        )}
      </div>
    </Card>
  )
}
