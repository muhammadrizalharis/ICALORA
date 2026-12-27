import { useEffect, useState } from 'react'
import { Layout } from './components/Layout'
import { Notice } from './components/ui'
import { api, ApiError } from './lib/api'
import { parseRoute } from './lib/format'
import { useRoute } from './lib/hooks'
import type { User } from './lib/types'
import { Account } from './pages/Account'
import { Admin } from './pages/Admin'
import { Citations } from './pages/Citations'
import { Compare } from './pages/Compare'
import { Dashboard } from './pages/Dashboard'
import { Documents } from './pages/Documents'
import { DocumentView } from './pages/DocumentView'
import { Help } from './pages/Help'
import { Login } from './pages/Login'
import { Reports } from './pages/Reports'
import { ReportView } from './pages/ReportView'

function Page({ page, id, user, onClosed }: { page: string; id: number | null; user: User; onClosed: () => void }) {
  if (!Number.isNaN(id)) {
    switch (page) {
      case '': return <Dashboard />
      case 'dokumen': return id === null ? <Documents /> : <DocumentView key={id} id={id} />
      case 'bandingkan': return <Compare key={id} initial={id} />
      case 'sitasi': return <Citations />
      case 'laporan': return id === null ? <Reports /> : <ReportView key={id} id={id} />
      case 'akun': return <Account user={user} onClosed={onClosed} />
      case 'bantuan': return <Help />
      case 'admin': if (user.role === 'admin') return <Admin me={user} />
    }
  }
  return <Notice>Halaman tidak ditemukan.</Notice>
}

export default function App() {
  const [page, id] = parseRoute(useRoute())
  // undefined: masih diperiksa; null: belum masuk
  const [user, setUser] = useState<User | null>()
  const [error, setError] = useState('')

  useEffect(() => {
    api.me().then(setUser, (e: ApiError) => (e.status === 401 ? setUser(null) : setError(e.message)))
  }, [])

  function leave() {
    location.hash = '/'
    setUser(null)
  }

  if (error) return <Notice>{error}</Notice>
  if (user === undefined) return null
  if (user === null) return <Login onSignedIn={setUser} />
  return (
    <Layout user={user} page={page} onLogout={() => void api.logout().catch(() => undefined).then(leave)}>
      <Page page={page} id={id} user={user} onClosed={leave} />
    </Layout>
  )
}
