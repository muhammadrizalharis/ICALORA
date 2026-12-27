export type Role = 'user' | 'admin'
export type Kind = 'compare' | 'citations' | 'style'
export type Status = 'waiting' | 'running' | 'done' | 'failed'
export type CitationStyle = 'apa' | 'number'

export interface User {
  id: number
  username: string
  name: string
  role: Role
  active: boolean
  created_at: string
}

export interface UserRow extends User {
  documents: number
  kilobytes: number
  reports: number
}

export interface Folder {
  id: number
  name: string
}

export interface Doc {
  id: number
  title: string
  folder_id: number | null
  words: number
  bytes: number
  created_at: string
}

export type DocDetail = Doc & { body: string; reports: number }

export interface Report {
  id: number
  kind: Kind
  title: string
  status: Status
  error: string
  /** Ringkasan hasil dalam satu baris; kosong selama belum selesai. */
  score: string
  created_at: string
  finished_at: string | null
}

export interface CompareOptions {
  min_words: number
  skip_quotes: boolean
  skip_references: boolean
}

export interface PairSummary {
  words: number
  same_words: number
  percent: number
  other_percent: number
  shingles: number
  vocabulary: number
  passage_count: number
}

export interface CompareResult {
  words: number
  counted_words: number
  quoted_words: number
  reference_words: number
  same_words: number
  percent: number
  pairs: PairSummary[]
}

export interface CitationRow {
  label: string
  count: number
  around: string
  note: string
  status: 'ok' | 'missing' | 'ambiguous'
}

export interface EntryRow {
  text: string
  cited: number
  missing: string[]
  same_as: number | null
}

export interface CitationsResult {
  style: CitationStyle
  has_references: boolean
  citations: CitationRow[]
  entries: EntryRow[]
  totals: Record<'citations' | 'unmatched' | 'ambiguous' | 'entries' | 'uncited' | 'incomplete', number>
}

type Count = [label: string, count: number]

export interface StyleResult {
  words: number
  sentences: number
  paragraphs: number
  minutes: number
  sentence_mean: number
  sentence_median: number
  sentence_spread: number
  sentence_groups: Count[]
  longest_sentences: [count: number, text: string][]
  word_length: number
  long_words: number
  different_words: number
  variety: number
  once: number
  lix: number
  top_words: Count[]
  phrases: Count[]
}

interface Used {
  id: number
  title: string
}

export type ReportDetail = Report & { documents: Used[] } & (
  | { kind: 'compare'; options: CompareOptions; result: CompareResult | null }
  | { kind: 'citations'; options: { style: string }; result: CitationsResult | null }
  | { kind: 'style'; options: object; result: StyleResult | { words: 0 } | null }
)

export interface Piece {
  text: string
  match: number | null
  skipped: boolean
}

export interface PairDetail {
  left: Piece[]
  right: Piece[]
}

export interface Overview {
  documents: number
  words: number
  folders: number
  reports: number
  limits: { documents: number; document_kb: number; reports: number }
}

export interface Policy {
  max_documents: number
  max_document_kb: number
  max_reports: number
  max_waiting: number
}

export interface AuditEntry {
  id: number
  at: string
  actor: string
  action: string
  detail: string
}
