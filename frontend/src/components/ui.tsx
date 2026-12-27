import { useState, type ButtonHTMLAttributes, type InputHTMLAttributes, type ReactNode, type SelectHTMLAttributes } from 'react'
import { STATUS } from '../lib/format'
import type { Status } from '../lib/types'

export const FIELD = 'w-full min-w-0 rounded-lg border border-line bg-white px-3 py-2 text-slate-900 disabled:opacity-60'
const LABEL = 'grid grid-cols-1 gap-1 text-sm text-slate-600'

export function Card({ title, action, children }: { title?: string; action?: ReactNode; children: ReactNode }) {
  return (
    <section className="min-w-0 rounded-xl border border-line bg-white p-4 shadow-sm">
      {(title || action) && (
        <div className="mb-3 flex flex-wrap items-center justify-between gap-3">
          <h2 className="min-w-0 font-semibold wrap-anywhere">{title}</h2>
          {action}
        </div>
      )}
      {children}
    </section>
  )
}

const VARIANTS = {
  primary: 'bg-brand font-semibold text-white hover:bg-indigo-800',
  quiet: 'border border-line bg-white text-slate-700 hover:bg-indigo-50',
  danger: 'bg-rose-700 font-semibold text-white hover:bg-rose-800',
}

export function Button({ variant = 'primary', className = '', ...props }: ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: keyof typeof VARIANTS
}) {
  return (
    <button
      type="button"
      className={`cursor-pointer rounded-lg px-3 py-2 text-sm disabled:cursor-not-allowed disabled:opacity-50 ${VARIANTS[variant]} ${className}`}
      {...props}
    />
  )
}

export function LinkButton({ href, children, download }: { href: string; children: ReactNode; download?: boolean }) {
  return <a href={href} download={download} className={`rounded-lg px-3 py-2 text-sm ${VARIANTS.quiet}`}>{children}</a>
}

/** Tombol yang baru bertindak pada klik kedua, dengan penjelasan akibatnya. */
export function ConfirmButton({ label, warning, busy, onConfirm }: {
  label: string
  warning: string
  busy?: boolean
  onConfirm: () => void
}) {
  const [asking, setAsking] = useState(false)
  if (!asking) return <Button variant="quiet" disabled={busy} onClick={() => setAsking(true)}>{label}</Button>
  return (
    <div role="group" aria-label={label} className="flex flex-wrap items-center gap-2 text-sm">
      <span>{warning}</span>
      <Button variant="danger" autoFocus disabled={busy} onClick={() => { setAsking(false); onConfirm() }}>Ya, hapus</Button>
      <Button variant="quiet" onClick={() => setAsking(false)}>Batal</Button>
    </div>
  )
}

export function Input({ label, hint, ...props }: InputHTMLAttributes<HTMLInputElement> & { label: string; hint?: string }) {
  return (
    <label className={LABEL}>
      {label}
      <input className={FIELD} {...props} />
      {hint && <span className="text-xs text-slate-500">{hint}</span>}
    </label>
  )
}

export function Select({ label, children, ...props }: SelectHTMLAttributes<HTMLSelectElement> & { label: string }) {
  return (
    <label className={LABEL}>
      {label}
      <select className={FIELD} {...props}>{children}</select>
    </label>
  )
}

export function Checkbox({ label, note, ...props }: InputHTMLAttributes<HTMLInputElement> & { label: string; note?: string }) {
  return (
    <label className="flex min-w-0 items-start gap-2 py-1 text-sm">
      <input type="checkbox" className="mt-0.5 size-4 shrink-0 accent-brand" {...props} />
      <span className="min-w-0 wrap-anywhere">
        {label}
        {note && <span className="text-slate-500"> · {note}</span>}
      </span>
    </label>
  )
}

export function Notice({ tone = 'error', children }: { tone?: 'error' | 'success' | 'info'; children: ReactNode }) {
  if (!children) return null
  const color = {
    error: 'border-rose-200 bg-rose-50 text-rose-900',
    success: 'border-emerald-200 bg-emerald-50 text-emerald-900',
    info: 'border-cyan-200 bg-cyan-50 text-cyan-950',
  }[tone]
  return (
    <p role={tone === 'error' ? 'alert' : tone === 'success' ? 'status' : undefined} className={`rounded-lg border px-4 py-3 text-sm ${color}`}>
      {children}
    </p>
  )
}

export function StatusLabel({ status }: { status: Status }) {
  return <span className={`shrink-0 text-sm font-medium ${STATUS[status].color}`}>{STATUS[status].label}</span>
}

export function Meter({ label, value, max }: { label: string; value: number; max: number }) {
  return (
    <progress
      aria-label={label}
      className="h-2 w-full overflow-hidden rounded-full accent-brand [&::-moz-progress-bar]:bg-brand [&::-webkit-progress-bar]:bg-line [&::-webkit-progress-value]:bg-brand"
      max={max}
      value={Math.min(value, max)}
    />
  )
}

export function Stat({ label, value, note }: { label: string; value: string; note?: string }) {
  return (
    <div className="min-w-0 rounded-xl border border-line bg-white p-4 shadow-sm">
      <p className="text-sm text-slate-600">{label}</p>
      <p className="text-2xl font-bold wrap-anywhere text-brand">{value}</p>
      {note && <p className="mt-1 text-xs text-slate-500">{note}</p>}
    </div>
  )
}

export function Empty({ children }: { children: ReactNode }) {
  return <p className="py-6 text-center text-sm text-slate-500">{children}</p>
}
