#!/usr/bin/env node
// Bandingkan berkas dari terminal lewat API, tanpa pustaka tambahan. Butuh Node.js 22.
//
//   node contoh/bandingkan.mjs ani tugas.md sumber-1.txt sumber-2.txt --keluar hasil.html
//
// Berkas pertama adalah yang diperiksa. Kata sandi dibaca dari terminal atau dari masukan standar.
// Dokumen yang diunggah dan laporannya dihapus lagi setelah selesai.
import { readFile, writeFile } from 'node:fs/promises'
import { basename } from 'node:path'
import { createInterface } from 'node:readline/promises'
import { Writable } from 'node:stream'
import { setTimeout as wait } from 'node:timers/promises'
import { parseArgs } from 'node:util'

const { values, positionals } = parseArgs({
  allowPositionals: true,
  options: {
    alamat: { type: 'string', default: 'http://localhost:8000' },
    kata: { type: 'string', default: '8' },
    keluar: { type: 'string' },
  },
})
const [username, target, ...others] = positionals
if (!others.length) {
  console.error('Pakai: node contoh/bandingkan.mjs PENGGUNA DIPERIKSA PEMBANDING... [--kata 8] [--keluar hasil.html] [--alamat URL]')
  process.exit(2)
}

let cookie = ''

async function call(path, method = 'GET', body) {
  const raw = body instanceof Uint8Array
  const response = await fetch(new URL(`/api${path}`, values.alamat), {
    method,
    headers: {
      'X-Requested-With': 'icalora',
      'Content-Type': raw ? 'application/octet-stream' : 'application/json',
      Cookie: cookie,
    },
    body: raw || body === undefined ? body : JSON.stringify(body),
  })
  const [session] = response.headers.getSetCookie()
  if (session) cookie = session.split(';')[0]
  if (!response.ok) {
    const { detail } = await response.json().catch(() => ({}))
    throw new Error(typeof detail === 'string' ? detail : `Permintaan ditolak (${response.status}).`)
  }
  return response
}

async function askPassword() {
  const hidden = new Writable({ write: (_chunk, _encoding, done) => done() })
  if (process.stdin.isTTY) process.stderr.write('Kata sandi: ')
  const reader = createInterface({ input: process.stdin, output: hidden, terminal: process.stdin.isTTY })
  const { value = '' } = await reader[Symbol.asyncIterator]().next()
  reader.close()
  if (process.stdin.isTTY) process.stderr.write('\n')
  return value
}

async function finished(id) {
  for (;;) {
    const report = await (await call(`/reports/${id}`)).json()
    if (report.status === 'done') return report
    if (report.status === 'failed') throw new Error(report.error)
    await wait(500)
  }
}

const uploaded = []

async function main() {
  await call('/auth/login', 'POST', { username, password: await askPassword() })
  for (const file of [target, ...others]) {
    const response = await call(`/documents/upload?name=${encodeURIComponent(basename(file))}`, 'POST', await readFile(file))
    uploaded.push((await response.json()).id)
  }
  const [document_id, ...compared] = uploaded
  const created = await call('/reports/compare', 'POST', { document_id, others: compared, min_words: Number(values.kata) })
  const { id, result } = await finished((await created.json()).id)
  console.log(`${result.percent}% dari ${target} sama persis (${result.same_words} dari ${result.counted_words} kata)`)
  result.pairs.forEach((pair, i) => {
    console.log(`  ${others[i]}: ${pair.percent}%, ${pair.passage_count} potongan, kosakata ${pair.vocabulary}%`)
  })
  if (values.keluar) {
    const format = values.keluar.endsWith('.md') ? 'md' : 'html'
    await writeFile(values.keluar, await (await call(`/reports/${id}/download?format=${format}`)).text())
    console.log(`Laporan ditulis ke ${values.keluar}`)
  }
}

try {
  await main()
} catch (error) {
  console.error(error.message)
  process.exitCode = 1
} finally {
  // Laporannya ikut terhapus bersama dokumennya.
  for (const id of uploaded) await call(`/documents/${id}`, 'DELETE').catch(() => undefined)
  if (cookie) await call('/auth/logout', 'POST').catch(() => undefined)
}
