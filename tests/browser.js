import { chromium } from 'playwright-core'
import assert from 'node:assert/strict'
const base = process.env.ATLAS_URL || 'http://localhost:5173'
const executablePath =
  process.env.CHROME_PATH ||
  (process.platform === 'darwin'
    ? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
    : '/usr/bin/google-chrome')
const browser = await chromium.launch({
  executablePath,
  headless: true,
  args: ['--enable-unsafe-swiftshader', '--no-first-run'],
})
try {
  for (const width of [1366, 390]) {
    const p = await browser.newPage({ viewport: { width, height: 880 }, reducedMotion: 'reduce' })
    p.setDefaultTimeout(24000)
    const errors = []
    p.on('pageerror', (e) => errors.push(e.message))
    p.on('response', (r) => {
      if (r.status() >= 400) errors.push(r.url() + ' ' + r.status())
    })
    const el = (id) => p.locator('#' + id)
    const jump = async (id) =>
      el(id).evaluate((node) => node.scrollIntoView({ behavior: 'instant', block: 'center' }))
    const ready = async (id, s) =>
      p.waitForFunction(([id, s]) => document.getElementById(id).textContent.includes(s), [id, s])
    await p.goto(base, { waitUntil: 'domcontentloaded' })
    await p.waitForSelector('.world.ready')
    const initial = await el('geo').innerHTML()
    await el('plus').click()
    await p.waitForFunction((s) => document.getElementById('geo').innerHTML !== s, initial)
    await el('home').click()
    if (width < 500) {
      await el('menu').click()
      await p.locator('nav a[href="#timing"]').click()
    } else {
      await p.locator('.primary').click()
      await p.locator('.cards a[href="#timing"]').click()
    }
    await p.waitForSelector('#rangeMap[width]')
    await ready('km', '3,391')
    await el('place').selectOption('witness')
    await p.click('#ringChoice [data-key="regular"]')
    await ready('km', '3,887')
    await jump('points')
    await p.waitForSelector('#points[data-site="U01"]')
    await ready('values', '43 returns')
    await el('rejected').check()
    await ready('excludedNo', '792 rejected')
    await el('expand3').click()
    await p.waitForSelector('dialog.enlarged[open] #points')
    await p.keyboard.press('Escape')
    await p.waitForSelector('.seafloor #points')
    await el('rejected').uncheck()
    await el('points').focus()
    await p.keyboard.press('Enter')
    await ready('readpoint', 'Beam')
    await p.click('#sites [data-key="U02"]')
    await ready('values', '47 returns')
    await el('channel').selectOption('echo')
    await el('stretch').fill('6')
    await ready('ratio', '6×')
    await el('replay').click()
    await p.waitForFunction(() => +document.getElementById('sweep').value < 1000)
    await el('reset3').click()
    await ready('ratio', '3×')
    await p.click('[data-plate="ping-U01"]')
    await p.waitForFunction(() => document.querySelector('dialog img').naturalWidth > 0)
    await p.keyboard.press('Escape')
    await jump('chip')
    await p.waitForSelector('#chip[data-frame="shadow-1"]')
    await ready('counts', '11,319 DN')
    await el('next').click()
    await p.waitForSelector('#chip[data-frame="shadow-2"]')
    await el('group').selectOption('colvo')
    await p.waitForSelector('#chip[data-frame="colvo-0"]')
    await el('frame').fill('62')
    await p.waitForSelector('#chip[data-frame="colvo-61"]')
    await jump('waves')
    await p.waitForSelector('.wave:nth-child(2) canvas[width]')
    await p.locator('.wave button').first().click()
    await p.waitForFunction(() => document.getElementById('clock').textContent !== '01:30:00 UTC')
    await p.locator('.wave button').first().click()
    await jump('ocean')
    await ready('errors', '101 km')
    await p.click('#models [data-key="1"]')
    await ready('errors', '647 km')
    await el('wind').selectOption('2')
    await el('day').fill('0')
    await ready('stamp', '8 Mar')
    await el('animate').click()
    await ready('stamp', '9 Mar')
    await el('animate').click()
    await jump('search')
    await el('search').fill('pressure drop')
    assert.ok((await p.locator('#results a').count()) > 0)
    await el('search').fill('no matching record 12345')
    await ready('summary', '0 of 100')
    await el('search').fill('')
    await el('more').click()
    assert.equal(await p.locator('#results a').count(), 20)
    assert.equal(await p.evaluate(() => document.documentElement.scrollWidth), width)
    await p.goto(new URL('/notebook/#sonar', base).href, { waitUntil: 'domcontentloaded' })
    await p.waitForSelector('#cutout[data-rendered="shadow-1"]', { state: 'attached' })
    await p.waitForSelector('#driftChart[data-rendered="0-0-14"]', { state: 'attached' })
    await ready('speed', '2,952 km/h')
    assert.equal(await p.evaluate(() => document.documentElement.scrollWidth), width)
    assert.deepEqual(errors, [])
    console.log(
      width +
        'px passed for globe, timing, 3D sonar, replay, image inspection, audio, drift, search and notebook'
    )
    await p.close()
  }
} finally {
  await browser.close()
}
