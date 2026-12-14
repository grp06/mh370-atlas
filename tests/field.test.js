import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync as read, existsSync } from 'node:fs'
const data = (key) => JSON.parse(read('public/field/' + key + '.json'))
test('All six detector windows preserve the archived sample positions and brightness', () => {
  const scans = Array.from({ length: 6 }, (_, i) => data('light-' + i))
  const expected = [0.9336, 0.9021, 0.9497, 0.7499, 0.7916, 0.6662]
  for (const [i, scan] of scans.entries()) {
    assert.equal(scan.values.length, 961)
    assert.ok(Math.abs(scan.values[480] - expected[i]) < 0.00006)
    assert.equal(scan.sources.length, 3)
    assert.ok(scan.sources.every((s) => s.startsWith('https://globalnightlight.s3.amazonaws.com/')))
  }
  const [a, b] = scans
  const km = Math.hypot((a.lat - b.lat) * 110.6, (a.lon - b.lon) * 110.9)
  assert.ok(km > 72.9 && km < 73.3)
})
test('One-second Isabu log and its display subset have the same endpoints', () => {
  const p = data('isabu')
  assert.equal((Date.parse(p.last) - Date.parse(p.first)) / 1000 + 1, p.samples)
  assert.equal(p.samples, 27697)
  assert.equal(p.points[0][0], 0)
  assert.equal(p.points.at(-1)[0], p.samples - 1)
  assert.ok(Math.abs(p.points.at(-1)[4] - 182.413) < 0.001)
  let km = 0
  for (let j = 1; j < p.points.length; j++) {
    const a = p.points[j - 1],
      b = p.points[j]
    assert.ok(b[0] > a[0] && b[0] - a[0] <= 60)
    if (a[3] >= 5000 !== b[3] >= 5000) assert.equal(b[0] - a[0], 1)
    if (a[3] >= 5000 && b[3] >= 5000) km += b[4] - a[4]
  }
  assert.ok(Math.abs(km - 25.601) < 0.003)
})
test('Counts exclude 8 March and neither position replay has to extrapolate', () => {
  const d = data('ships')
  for (const [h, n] of [
    [0, 25],
    [10000, 43],
  ]) {
    assert.equal(d[h].counts.length, 365)
    assert.equal(d[h].counts[66], 2)
    assert.equal(d[h].counts.filter((c, i) => i !== 66 && c >= 2).length, n)
  }
  for (const ship of d.tracks) {
    assert.ok(ship.obs[0][0] < -10800 && ship.obs.at(-1)[0] > 10800)
    assert.ok(ship.gaps.every((km) => km <= 10))
  }
})
test('Each of the 59 review notes maps to a row in the comparison sheets', () => {
  const notes = data('sonar')
  assert.equal(notes.length, 59)
  assert.equal(notes[2][0], 'match-2398')
  assert.equal(notes.filter((n) => n[1] === 'Long ridge').length, 19)
  assert.equal(notes.filter((n) => n[1] === 'Edge nearby').length, 13)
  for (let i = 0; i < 10; i++) {
    const b = read('public/field/sonar-' + i + '.png')
    assert.equal(b.readUInt32BE(16), 609)
    assert.equal(b.readUInt32BE(20), 216 * (i === 9 ? 5 : 6))
  }
  assert.ok(existsSync('public/field/controls.png'))
})
