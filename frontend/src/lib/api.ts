import type {
  AuditEntry, CompareOptions, Doc, DocDetail, Folder, Kind, Overview, PairDetail, Policy, Report, ReportDetail, Role,
  User, UserRow,
} from './types'

export class ApiError extends Error {
  readonly status: number

  constructor(message: string, status: number) {
    super(message)
    this.status = status
  }
}

const FIELDS: Record<string, string> = {
  username: 'Nama pengguna harus 3–32 huruf kecil, angka, titik, atau tanda hubung.',
  name: 'Nama harus diawali huruf dan tidak terlalu panjang.',
  password: 'Kata sandi harus 10–128 huruf.',
  new: 'Kata sandi baru harus 10–128 huruf.',
  title: 'Judul harus 1–120 huruf.',
  body: 'Teksnya terlalu panjang atau memuat karakter yang rusak.',
  others: 'Pilih 1–10 dokumen pembanding.',
  min_words: 'Potongan terpendek harus 5–20 kata.',
}

export function explain(detail: unknown, status: number): string {
  if (typeof detail === 'string') return detail
  const field = Array.isArray(detail) ? String(detail[0]?.loc?.at(-1)) : ''
  return FIELDS[field] ?? (status === 422 ? 'Isian belum benar.' : 'Server tidak merespons. Coba lagi.')
}

async function request<T>(path: string, method = 'GET', body?: unknown): Promise<T> {
  const raw = body instanceof Blob
  const response = await fetch(`/api${path}`, {
    method,
    headers: {
      'X-Requested-With': 'icalora',
      ...(body !== undefined && { 'Content-Type': raw ? 'application/octet-stream' : 'application/json' }),
    },
    body: body === undefined ? undefined : raw ? body : JSON.stringify(body),
  }).catch(() => {
    throw new ApiError('Tidak bisa terhubung ke server.', 0)
  })
  if (!response.ok) {
    const { detail } = await response.json().catch(() => ({ detail: null }))
    throw new ApiError(explain(detail, response.status), response.status)
  }
  return response.status === 204 ? (undefined as T) : response.json()
}

const query = (values: Record<string, string | number | null | undefined>) =>
  new URLSearchParams(Object.entries(values).flatMap(([k, v]) => (v == null ? [] : [[k, String(v)]]))).toString()

export const api = {
  config: () => request<{ allow_registration: boolean }>('/auth/config'),
  me: () => request<User>('/auth/me'),
  login: (username: string, password: string) => request<User>('/auth/login', 'POST', { username, password }),
  register: (username: string, name: string, password: string) =>
    request<User>('/auth/register', 'POST', { username, name, password }),
  logout: () => request<void>('/auth/logout', 'POST'),
  changePassword: (old: string, next: string) => request<void>('/auth/password', 'POST', { old, new: next }),
  closeAccount: (password: string) => request<void>('/auth/close', 'POST', { password }),

  overview: () => request<Overview>('/overview'),
  folders: () => request<Folder[]>('/folders'),
  createFolder: (name: string) => request<Folder>('/folders', 'POST', { name }),
  renameFolder: (id: number, name: string) => request<Folder>(`/folders/${id}`, 'PUT', { name }),
  deleteFolder: (id: number) => request<void>(`/folders/${id}`, 'DELETE'),
  documents: () => request<Doc[]>('/documents'),
  document: (id: number) => request<DocDetail>(`/documents/${id}`),
  paste: (title: string, body: string, folder_id: number | null) =>
    request<Doc>('/documents', 'POST', { title, body, folder_id }),
  upload: (file: File, folder_id: number | null) =>
    request<Doc>(`/documents/upload?${query({ name: file.name, folder_id })}`, 'POST', file),
  updateDocument: (id: number, title: string, folder_id: number | null) =>
    request<Doc>(`/documents/${id}`, 'PUT', { title, folder_id }),
  deleteDocument: (id: number) => request<void>(`/documents/${id}`, 'DELETE'),

  reports: (options: { kind?: Kind; before?: number; limit?: number } = {}) => request<Report[]>(`/reports?${query(options)}`),
  report: (id: number) => request<ReportDetail>(`/reports/${id}`),
  pair: (id: number, pair: number) => request<PairDetail>(`/reports/${id}/pairs/${pair}`),
  compare: (document_id: number, others: number[], options: CompareOptions) =>
    request<Report>('/reports/compare', 'POST', { document_id, others, ...options }),
  citations: (document_id: number, style: string) => request<Report>('/reports/citations', 'POST', { document_id, style }),
  style: (document_id: number) => request<Report>('/reports/style', 'POST', { document_id }),
  deleteReport: (id: number) => request<void>(`/reports/${id}`, 'DELETE'),
  downloadUrl: (id: number, format: 'html' | 'md') => `/api/reports/${id}/download?format=${format}`,

  users: () => request<UserRow[]>('/manage/users'),
  updateUser: (id: number, role: Role, active: boolean) => request<User>(`/manage/users/${id}`, 'PUT', { role, active }),
  policy: () => request<Policy>('/manage/policy'),
  updatePolicy: (policy: Policy) => request<Policy>('/manage/policy', 'PUT', policy),
  audit: () => request<AuditEntry[]>('/manage/audit'),
}
