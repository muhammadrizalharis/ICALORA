import { useState } from 'react'
import { DocumentForm } from '../components/DocumentForm'
import { Folders, type Selected } from '../components/Folders'
import { Card, Empty, Input, Notice } from '../components/ui'
import { api } from '../lib/api'
import { dateTime, number, size } from '../lib/format'
import { useData } from '../lib/hooks'

export function Documents() {
  const documents = useData(api.documents)
  const folders = useData(api.folders)
  const overview = useData(api.overview)
  const [selected, setSelected] = useState<Selected>(null)
  const [search, setSearch] = useState('')
  if (!documents.data || !folders.data) return <Notice>{documents.error || folders.error}</Notice>

  const counts = new Map<number | null, number>()
  for (const { folder_id } of documents.data) counts.set(folder_id, (counts.get(folder_id) ?? 0) + 1)
  const shown = documents.data.filter((document) =>
    (selected === null || (document.folder_id ?? 0) === selected) && document.title.toLowerCase().includes(search.toLowerCase()))
  const names = new Map(folders.data.map((folder) => [folder.id, folder.name]))

  return (
    <div className="grid grid-cols-1 items-start gap-5 md:grid-cols-[18rem_minmax(0,1fr)] md:grid-rows-[auto_1fr]">
      <Folders
        folders={folders.data}
        counts={counts}
        selected={selected}
        onSelect={setSelected}
        onChanged={() => Promise.all([folders.reload(), documents.reload()])}
      />
      <div className="min-w-0 md:col-start-2 md:row-span-2 md:row-start-1">
        <Card title="Dokumen saya">
          <Input label="Cari judul" type="search" value={search} onChange={(e) => setSearch(e.target.value)} />
          {shown.length === 0 && <Empty>{documents.data.length ? 'Tidak ada yang cocok.' : 'Belum ada dokumen.'}</Empty>}
          <ul className="mt-2 divide-y divide-line">
            {shown.map((document) => (
              <li key={document.id}>
                <a href={`#/dokumen/${document.id}`} className="block rounded-lg px-2 py-3 hover:bg-indigo-50">
                  <span className="block font-medium wrap-anywhere">{document.title}</span>
                  <span className="block text-sm wrap-anywhere text-slate-500">
                    {document.folder_id !== null && `${names.get(document.folder_id)} · `}
                    {number(document.words)} kata · {size(document.bytes)} · {dateTime(document.created_at)}
                  </span>
                </a>
              </li>
            ))}
          </ul>
        </Card>
      </div>
      <DocumentForm folders={folders.data} limitKb={overview.data?.limits.document_kb ?? 200} onAdded={() => void documents.reload()} />
    </div>
  )
}
