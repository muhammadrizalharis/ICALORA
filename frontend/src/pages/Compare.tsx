import { useState, type FormEvent } from 'react'
import { DocumentSelect } from '../components/DocumentSelect'
import { Button, Card, Checkbox, Empty, Input, LinkButton, Notice } from '../components/ui'
import { api } from '../lib/api'
import { byFolder, number } from '../lib/format'
import { useAction, useData } from '../lib/hooks'

const MAX_OTHERS = 10

export function Compare({ initial }: { initial: number | null }) {
  const documents = useData(api.documents)
  const folders = useData(api.folders)
  const [target, setTarget] = useState(initial)
  const [picked, setPicked] = useState<number[]>([])
  const { busy, error, run } = useAction()
  if (!documents.data || !folders.data) return <Notice>{documents.error || folders.error}</Notice>
  if (documents.data.length < 2) {
    return (
      <Card title="Bandingkan">
        <Empty>Butuh paling sedikit dua dokumen.</Empty>
        <p className="text-center"><LinkButton href="#/dokumen">Tambah dokumen</LinkButton></p>
      </Card>
    )
  }

  const candidates = documents.data.filter((document) => document.id !== target)
  const others = picked.filter((id) => id !== target)

  function toggle(ids: number[], on: boolean) {
    const rest = others.filter((id) => !ids.includes(id))
    setPicked(on ? [...rest, ...ids].slice(0, MAX_OTHERS) : rest)
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    void run(async () => {
      if (target === null) throw new Error('Pilih dokumen yang diperiksa.')
      const report = await api.compare(target, others, {
        min_words: Number(form.get('min_words')),
        skip_quotes: form.has('skip_quotes'),
        skip_references: form.has('skip_references'),
      })
      location.hash = `/laporan/${report.id}`
    })
  }

  return (
    <form className="grid grid-cols-1 items-start gap-5 md:grid-cols-[minmax(0,1fr)_18rem]" onSubmit={submit}>
      <Card title="Dokumen">
        <DocumentSelect label="Dokumen yang diperiksa" documents={documents.data} folders={folders.data} value={target} onChange={setTarget} />
        <fieldset className="mt-4 min-w-0">
          <legend className="text-sm text-slate-600">Pembanding ({others.length} dari paling banyak {MAX_OTHERS})</legend>
          <div className="mt-2 grid max-h-[26rem] grid-cols-1 gap-3 overflow-auto rounded-lg border border-line p-3">
            {byFolder(candidates, folders.data).map((group, i) => {
              const ids = group.documents.map((document) => document.id)
              const all = ids.every((id) => others.includes(id))
              return (
                <div key={i} role="group" aria-label={group.name}>
                  <div className="flex items-center justify-between gap-3">
                    <span className="min-w-0 text-sm font-semibold wrap-anywhere">{group.name}</span>
                    <button type="button" className="shrink-0 cursor-pointer text-sm text-accent underline" onClick={() => toggle(ids, !all)}>
                      {all ? 'Lepas semua' : 'Pilih semua'}
                    </button>
                  </div>
                  {group.documents.map((document) => (
                    <Checkbox
                      key={document.id}
                      label={document.title}
                      note={`${number(document.words)} kata`}
                      checked={others.includes(document.id)}
                      disabled={others.length >= MAX_OTHERS && !others.includes(document.id)}
                      onChange={(e) => toggle([document.id], e.target.checked)}
                    />
                  ))}
                </div>
              )
            })}
          </div>
        </fieldset>
      </Card>
      <Card title="Aturan">
        <div className="grid grid-cols-1 gap-3">
          <Input
            label="Potongan terpendek (kata)"
            name="min_words"
            type="number"
            min={5}
            max={20}
            defaultValue={8}
            hint="Makin kecil, makin banyak yang ditandai, termasuk ungkapan umum."
            required
          />
          <div>
            <Checkbox label="Lewati kutipan bertanda petik" name="skip_quotes" defaultChecked />
            <Checkbox label="Lewati daftar pustaka" name="skip_references" defaultChecked />
          </div>
          <Notice>{error}</Notice>
          <Button type="submit" disabled={busy || others.length === 0}>Bandingkan</Button>
        </div>
      </Card>
    </form>
  )
}
