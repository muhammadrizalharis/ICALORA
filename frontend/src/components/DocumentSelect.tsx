import { byFolder, number } from '../lib/format'
import type { Doc, Folder } from '../lib/types'
import { Select } from './ui'

interface Props {
  label: string
  documents: Doc[]
  folders: Folder[]
  value: number | null
  onChange: (id: number | null) => void
}

export function DocumentSelect({ label, documents, folders, value, onChange }: Props) {
  return (
    <Select label={label} value={value ?? ''} onChange={(e) => onChange(Number(e.target.value) || null)} required>
      <option value="">Pilih dokumen</option>
      {byFolder(documents, folders).map((group, i) => (
        <optgroup key={i} label={group.name}>
          {group.documents.map((document) => (
            <option key={document.id} value={document.id}>{document.title} ({number(document.words)} kata)</option>
          ))}
        </optgroup>
      ))}
    </Select>
  )
}
