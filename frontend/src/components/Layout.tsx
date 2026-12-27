import type { ReactNode } from 'react'
import type { User } from '../lib/types'
import { Button } from './ui'

const PAGES = [
  { route: '', label: 'Dasbor' },
  { route: 'dokumen', label: 'Dokumen' },
  { route: 'bandingkan', label: 'Bandingkan' },
  { route: 'sitasi', label: 'Sitasi' },
  { route: 'laporan', label: 'Laporan' },
  { route: 'admin', label: 'Admin', adminOnly: true },
  { route: 'akun', label: 'Akun' },
  { route: 'bantuan', label: 'Bantuan' },
]

interface Props {
  user: User
  page: string
  onLogout: () => void
  children: ReactNode
}

export function Brand() {
  return <span className="bg-gradient-to-r from-brand to-accent bg-clip-text text-transparent">ICALORA</span>
}

export function Layout({ user, page, onLogout, children }: Props) {
  return (
    <div className="mx-auto grid max-w-6xl grid-cols-1 gap-5 px-4 py-5">
      <header className="flex flex-wrap items-center justify-between gap-3">
        <a href="#/" className="text-2xl font-extrabold tracking-wide"><Brand /></a>
        <div className="flex min-w-0 items-center gap-3 text-sm text-slate-600">
          <span className="truncate">{user.name}</span>
          <Button variant="quiet" onClick={onLogout}>Keluar</Button>
        </div>
      </header>
      <nav aria-label="Menu utama" className="flex flex-wrap gap-1 border-b border-line pb-2">
        {PAGES.filter((item) => !item.adminOnly || user.role === 'admin').map((item) => (
          <a
            key={item.route}
            href={`#/${item.route}`}
            aria-current={page === item.route ? 'page' : undefined}
            className="rounded-lg px-3 py-1.5 text-sm text-slate-600 hover:bg-indigo-50 aria-[current]:bg-indigo-100 aria-[current]:font-semibold aria-[current]:text-brand"
          >
            {item.label}
          </a>
        ))}
      </nav>
      <main className="grid min-w-0 grid-cols-1 gap-5">{children}</main>
    </div>
  )
}
