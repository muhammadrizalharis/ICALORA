import { useState, type FormEvent } from 'react'
import { Button, Card, ConfirmButton, Input, Notice } from '../components/ui'
import { api } from '../lib/api'
import { dateTime } from '../lib/format'
import { useAction } from '../lib/hooks'
import type { User } from '../lib/types'

function CloseAccount({ onClosed }: { onClosed: () => void }) {
  const [password, setPassword] = useState('')
  const { busy, error, run } = useAction()
  return (
    <Card title="Hapus akun">
      <div className="grid grid-cols-1 gap-3">
        <p className="text-sm text-slate-600">Semua dokumen, folder, dan laporan Anda ikut terhapus. Tidak bisa dikembalikan.</p>
        <Input
          label="Kata sandi untuk menghapus akun"
          type="password"
          autoComplete="current-password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        <Notice>{error}</Notice>
        <ConfirmButton
          label="Hapus akun saya"
          warning="Hapus semuanya?"
          busy={busy || !password}
          onConfirm={() => void run(() => api.closeAccount(password)).then((done) => done && onClosed())}
        />
      </div>
    </Card>
  )
}

export function Account({ user, onClosed }: { user: User; onClosed: () => void }) {
  const [saved, setSaved] = useState(false)
  const { busy, error, run } = useAction()

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const element = event.currentTarget
    const form = new FormData(element)
    const done = await run(() => api.changePassword(String(form.get('old')), String(form.get('new'))))
    setSaved(done)
    if (done) element.reset()
  }

  return (
    <div className="grid grid-cols-1 items-start gap-5 md:grid-cols-2">
      <div className="grid min-w-0 grid-cols-1 gap-5">
        <Card title="Akun">
          <dl className="grid grid-cols-[8rem_minmax(0,1fr)] gap-y-2 text-sm wrap-anywhere">
            <dt className="text-slate-600">Nama</dt><dd>{user.name}</dd>
            <dt className="text-slate-600">Nama pengguna</dt><dd>{user.username}</dd>
            <dt className="text-slate-600">Peran</dt><dd>{user.role === 'admin' ? 'Admin' : 'Pengguna'}</dd>
            <dt className="text-slate-600">Terdaftar</dt><dd>{dateTime(user.created_at)}</dd>
          </dl>
        </Card>
        <CloseAccount onClosed={onClosed} />
      </div>
      <Card title="Ganti kata sandi">
        <form className="grid grid-cols-1 gap-3" onSubmit={submit} onChange={() => setSaved(false)}>
          <Input label="Kata sandi lama" name="old" type="password" autoComplete="current-password" required />
          <Input label="Kata sandi baru (minimal 10 huruf)" name="new" type="password" autoComplete="new-password" minLength={10} required />
          <Notice>{error}</Notice>
          <Notice tone="success">{saved && 'Kata sandi diganti. Perangkat lain sudah dikeluarkan.'}</Notice>
          <Button type="submit" disabled={busy}>Ganti kata sandi</Button>
        </form>
      </Card>
    </div>
  )
}
