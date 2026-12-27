import type { Doc, Folder, Kind, Status } from './types.ts'

export const STATUS: Record<Status, { label: string; color: string }> = {
  waiting: { label: 'Menunggu', color: 'text-amber-700' },
  running: { label: 'Dihitung', color: 'text-accent' },
  done: { label: 'Selesai', color: 'text-emerald-700' },
  failed: { label: 'Gagal', color: 'text-rose-700' },
}

export const KIND: Record<Kind, string> = { compare: 'Perbandingan', citations: 'Sitasi', style: 'Gaya tulis' }

/** Server mengirim waktu UTC tanpa penanda zona. */
export function parseTime(value: string): Date {
  return new Date(`${value}Z`)
}

export function dateTime(value: string): string {
  return parseTime(value).toLocaleString('id-ID', { dateStyle: 'medium', timeStyle: 'short' })
}

export function number(value: number, digits = 1): string {
  return value.toLocaleString('id-ID', { maximumFractionDigits: digits })
}

export function percent(value: number): string {
  return `${number(value)}%`
}

export function size(bytes: number): string {
  return `${number(Math.max(bytes / 1024, 0.1))} KB`
}

/** Kelompokkan menurut folder, urut nama, dengan yang tanpa folder di akhir. Folder kosong tidak ikut. */
export function byFolder(documents: Doc[], folders: Folder[]): { name: string; documents: Doc[] }[] {
  const groups = folders.map((folder) => ({
    name: folder.name,
    documents: documents.filter((document) => document.folder_id === folder.id),
  }))
  const loose = documents.filter((document) => document.folder_id === null)
  return [...groups, { name: 'Tanpa folder', documents: loose }].filter((group) => group.documents.length > 0)
}

/** Nomor potongan berikutnya, berputar kembali ke awal setelah yang terakhir. */
export function step(current: number | null, by: 1 | -1, count: number): number {
  if (current === null) return by === 1 ? 1 : count
  return ((current - 1 + by + count) % count) + 1
}

/** "laporan/12" menjadi ["laporan", 12]. Nomor yang salah menjadi NaN. */
export function parseRoute(route: string): [page: string, id: number | null] {
  const [page = '', id] = route.split('/')
  return [page, id === undefined ? null : /^\d{1,15}$/.test(id) ? Number(id) : NaN]
}
