import { useState, type FormEvent } from 'react'
import { Brand } from '../components/Layout'
import { Button, Card, Input, Notice } from '../components/ui'
import { api } from '../lib/api'
import { useAction, useData } from '../lib/hooks'
import type { User } from '../lib/types'

export function Login({ onSignedIn }: { onSignedIn: (user: User) => void }) {
  const [registering, setRegistering] = useState(false)
  const { data: config } = useData(api.config)
  const { busy, error, run } = useAction()

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    const value = (name: string) => String(form.get(name) ?? '')
    void run(async () => {
      onSignedIn(registering
        ? await api.register(value('username'), value('name'), value('password'))
        : await api.login(value('username'), value('password')))
    })
  }

  return (
    <main className="mx-auto grid min-h-screen max-w-sm content-center gap-5 px-4 py-10">
      <div className="text-center">
        <h1 className="text-4xl font-extrabold tracking-wide"><Brand /></h1>
        <p className="mt-2 text-slate-600">Bandingkan tulisan, periksa sitasi, dan pahami hasilnya.</p>
      </div>
      <Card title={registering ? 'Buat akun' : 'Masuk'}>
        <form className="grid grid-cols-1 gap-3" onSubmit={submit}>
          <Input label="Nama pengguna" name="username" autoComplete="username" autoCapitalize="none" required />
          {registering && <Input label="Nama lengkap" name="name" autoComplete="name" required />}
          <Input
            label={registering ? 'Kata sandi (minimal 10 huruf)' : 'Kata sandi'}
            name="password"
            type="password"
            autoComplete={registering ? 'new-password' : 'current-password'}
            minLength={registering ? 10 : undefined}
            required
          />
          <Notice>{error}</Notice>
          <Button type="submit" disabled={busy}>{registering ? 'Daftar' : 'Masuk'}</Button>
        </form>
      </Card>
      {config?.allow_registration && (
        <Button variant="quiet" onClick={() => setRegistering(!registering)}>
          {registering ? 'Sudah punya akun? Masuk' : 'Belum punya akun? Daftar'}
        </Button>
      )}
    </main>
  )
}
