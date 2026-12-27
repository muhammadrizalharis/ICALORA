import { useCallback, useEffect, useRef, useState } from 'react'

/** Halaman yang sedang dibuka, disimpan di alamat (#/laporan) supaya tombol kembali berfungsi. */
export function useRoute(): string {
  const [route, setRoute] = useState(() => location.hash.slice(2))
  useEffect(() => {
    const update = () => setRoute(location.hash.slice(2))
    addEventListener('hashchange', update)
    return () => removeEventListener('hashchange', update)
  }, [])
  return route
}

export interface Loaded<T> {
  data: T | null
  error: string
  reload: () => Promise<void>
}

/** Ambil data, lalu ulangi tiap `interval` milidetik. Berhenti sementara saat tab tidak terlihat. */
export function useData<T>(load: () => Promise<T>, interval?: number): Loaded<T> {
  const [data, setData] = useState<T | null>(null)
  const [error, setError] = useState('')
  const latest = useRef(0)

  const reload = useCallback(async () => {
    const turn = ++latest.current
    try {
      const next = await load()
      if (turn !== latest.current) return
      setData(next)
      setError('')
    } catch (e) {
      if (turn === latest.current) setError((e as Error).message)
    }
  }, [load])

  useEffect(() => {
    void reload()
    if (!interval) return
    const timer = setInterval(() => {
      if (!document.hidden) void reload()
    }, interval)
    return () => clearInterval(timer)
  }, [reload, interval])

  return { data, error, reload }
}

/** Jalankan tindakan sambil mencatat kesalahan dan mencegah klik ganda. */
export function useAction() {
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const run = useCallback(async (action: () => Promise<unknown>): Promise<boolean> => {
    setBusy(true)
    setError('')
    try {
      await action()
      return true
    } catch (e) {
      setError((e as Error).message)
      return false
    } finally {
      setBusy(false)
    }
  }, [])
  return { busy, error, run }
}
