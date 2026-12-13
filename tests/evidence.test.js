import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync as read, existsSync } from 'node:fs'
import { inflateSync } from 'node:zlib'
const data = (id, ext = 'json') => read('public/data/' + id + '.' + ext)
const json = (id) => JSON.parse(data(id))
function unpack(id, Type) {
  const bytes = inflateSync(data(id, 'bin'))
  return new Type(bytes.buffer, bytes.byteOffset, bytes.byteLength / Type.BYTES_PER_ELEMENT)
}
test('Six location comparisons use the right ring and WGS 84 endpoints', () => {
  const { logon, regular } = json('geometry')
  assert.deepEqual(logon.trough.line[0], [74.5, -9])
  assert.ok(Math.abs(logon.trough.km - 3390.605) < 0.001)
  assert.equal(Math.round(regular.witness.km), 3887)
  assert.equal(Math.round(logon.sonar.km), 3950)
  for (const event of [logon, regular])
    for (const key of ['trough', 'sonar', 'witness']) {
      const [x, y] = event[key].line.at(-1)
      assert.ok(event.ring.some(([a, b]) => Math.hypot(a - x, b - y) < 0.8))
    }
})
test('Public point clouds preserve each 32 m core and its chronological ping sequence', () => {
  for (const [site, total, expected] of [
    ['U01', 2963, 43],
    ['U02', 3788, 47],
  ]) {
    const m = json('sites')[site],
      a = data(site, 'bin')
    const rows = new Float32Array(a.buffer, a.byteOffset, a.byteLength / 4)
    assert.equal(rows.length, total * 11)
    const core = []
    for (let i = 0; i < rows.length; i += 11) {
      const r = rows.slice(i, i + 11)
      assert.ok(r.every(Number.isFinite) && r[8] < 310)
      if (i > 0) assert.ok(r[10] >= rows[i - 1])
      if (r[8] < 32) core.push(r)
    }
    assert.equal(core.length, expected)
    assert.equal(new Set(core.map((r) => r[9] + '-' + r[6])).size, m.n_pings)
    for (const [idx, field] of [
      [2, 'median_depth_m'],
      [3, 'median_height_m'],
      [5, 'horizontal_m'],
    ]) {
      const median = core.map((r) => r[idx]).sort((a, b) => a - b)[Math.floor(core.length / 2)]
      assert.ok(Math.abs(median - m[field]) < 0.001)
    }
  }
})
test('All 499 Landsat cutouts have the original dimensions, source and center reading', () => {
  const chips = json('chips')
  let count = 0
  for (const [k, n] of [
    ['open', 101],
    ['drift', 101],
    ['shadow', 201],
    ['colvo', 201],
  ]) {
    const a = unpack('chip_' + k, Uint16Array)
    assert.equal(a.length, chips[k].length * n * n)
    for (const s of chips[k]) {
      assert.ok(a[s.i * n * n + Math.floor((n * n) / 2)] > 0)
      assert.ok(s.hi > s.lo)
      assert.match(chips.urls[s.src], /^https:\/\/storage\.googleapis\.com/)
      count++
    }
    if (k === 'shadow') assert.equal(a[n * n + Math.floor((n * n) / 2)], 11319)
  }
  assert.equal(count, 499)
  assert.equal(chips.colvo.filter((c) => c.diff <= 10).length, 19)
})
test('Both current models start together and have different buoy errors', () => {
  const paths = unpack('floats', Int16Array)
  assert.equal(paths.length, 2 * 18 * 2 * 1936)
  assert.deepEqual(paths.slice(0, 3872), paths.slice(paths.length / 2, paths.length / 2 + 3872))
  const tracks = JSON.parse(read('public/media/drifters.json')).filter((t) => t.id !== '101668')
  assert.deepEqual(
    tracks.map((t) => Math.round(t.track.at(-1)[6])),
    [101, 647]
  )
})
test('Two mono PCM waveforms each compress 270 seconds to nine', () => {
  for (const id of [3250, 3315]) {
    const wav = read('public/media/imos-' + id + '.wav')
    assert.equal(wav.toString('ascii', 0, 4), 'RIFF')
    assert.equal(wav.readUInt16LE(22), 1)
    assert.equal(wav.readUInt32LE(24), 12000)
    assert.equal(wav.readUInt32LE(40), 12000 * 2 * 9)
  }
})
test('Source keys are unique, and each notebook image and data file ships', () => {
  const assets = JSON.parse(read('research/notebook.json')),
    sources = json('sources')
  const keys = new Set(sources.map((r) => r.key))
  assert.equal(keys.size, 100)
  assert.equal(sources.length, 100)
  for (const r of sources) {
    const url = new URL(r.url)
    assert.equal(url.protocol, 'https:')
    assert.equal(url.username + url.password, '')
  }
  for (const key of read('src/chapters.html', 'utf8').matchAll(/data-source="([^"]+)"/g))
    assert.ok(keys.has(key[1]))
  for (const file of Object.values({ ...assets.img, ...assets.bin }))
    assert.ok(existsSync('public' + file), file)
  for (const f of ['share.jpg', 'media/globe.webp', 'pdf/mh370-search.pdf', 'notebook/index.html'])
    assert.ok(existsSync('public/' + f))
})

test('Rejected soundings stay in a separate overlay, preserving the documented counts', () => {
  const excluded = json('excluded')
  for (const [id, n, near] of [
    ['U01', 792, 179],
    ['U02', 184, 32],
  ]) {
    const rows = excluded[id]
    assert.equal(rows.length, n)
    assert.equal(rows.filter(([x, y]) => Math.hypot(x, y) < 125).length, near)
    assert.equal(rows.filter(([x, y]) => Math.hypot(x, y) < 32).length, 1)
    assert.ok(
      rows.every(
        ([x, y, z, t], i) => Math.hypot(x, y) < 310 && Number.isFinite(z) && (!i || rows[i - 1][3] <= t)
      )
    )
  }
})
