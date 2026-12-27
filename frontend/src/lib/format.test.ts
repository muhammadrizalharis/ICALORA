import assert from 'node:assert/strict'
import { test } from 'node:test'
import { byFolder, number, parseRoute, percent, size, step } from './format.ts'
import type { Doc } from './types.ts'

const doc = (id: number, folder_id: number | null): Doc => ({
  id, folder_id, title: `Dokumen ${id}`, words: 1, bytes: 1, created_at: '2026-01-01T00:00:00',
})

test('angka memakai koma dan titik Indonesia', () => {
  assert.equal(number(12345.67), '12.345,7')
  assert.equal(percent(40), '40%')
  assert.equal(size(10), '0,1 KB')
  assert.equal(size(2048), '2 KB')
})

test('dokumen dikelompokkan menurut folder', () => {
  const groups = byFolder([doc(1, 7), doc(2, null), doc(3, 7)], [{ id: 7, name: 'Bab 1' }, { id: 8, name: 'Kosong' }])
  assert.deepEqual(groups.map((group) => [group.name, group.documents.map(({ id }) => id)]), [
    ['Bab 1', [1, 3]],
    ['Tanpa folder', [2]],
  ])
})

test('perpindahan potongan berputar di kedua ujung', () => {
  assert.equal(step(null, 1, 5), 1)
  assert.equal(step(null, -1, 5), 5)
  assert.equal(step(5, 1, 5), 1)
  assert.equal(step(1, -1, 5), 5)
  assert.equal(step(1, 1, 1), 1)
})

test('alamat halaman dibaca dengan aman', () => {
  assert.deepEqual(parseRoute(''), ['', null])
  assert.deepEqual(parseRoute('laporan'), ['laporan', null])
  assert.deepEqual(parseRoute('laporan/12'), ['laporan', 12])
  for (const wrong of ['laporan/', 'laporan/-1', 'laporan/1e9', 'laporan/12abc', 'laporan/../users']) {
    assert.ok(Number.isNaN(parseRoute(wrong)[1]), wrong)
  }
})
