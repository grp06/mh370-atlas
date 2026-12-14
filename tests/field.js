import { chromium } from 'playwright-core'
import assert from 'node:assert/strict'
const base = process.env.ATLAS_URL || 'http://localhost:5173'
const browser = await chromium.launch({
  executablePath:
    process.env.CHROME_PATH ||
    (process.platform === 'darwin'
      ? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
      : '/usr/bin/google-chrome'),
  headless: true,
  args: ['--enable-unsafe-swiftshader', '--no-first-run'],
})
try {
  for (const width of [1344, 390]) {
    const page = await browser.newPage({ viewport: { width, height: 880 }, reducedMotion: 'reduce' })
    const errors = []
    page.setDefaultTimeout(9000)
    page.on('pageerror', (e) => errors.push(e.message))
    page.on('response', (r) => {
      if (r.status() >= 400) errors.push([r.status(), r.url()])
    })
    for (const path of [
      '',
      'sumatra',
      'sonar',
      'voyages',
      'seventh-arc',
      'chagos',
      'diego-garcia',
      'open',
      'field/trough.html',
    ]) {
      await page.goto(new URL(path + (path && !path.endsWith('html') ? '/' : ''), base).href)
      const el = (id) => page.locator('#' + id)
      if (!path) {
        await page.waitForSelector('.world.ready')
        assert.equal(await page.locator('.cards a').count(), 8)
      }
      if (path === 'sumatra') {
        await page.waitForFunction(() =>
          document.querySelector('#probe')?.textContent.includes('0.9336')
        )
        await el('choice').selectOption({ index: 1 })
        assert.match(await el('probe').innerText(), /0.9497/)
        await el('light0').press('ArrowRight')
        assert.match(await el('probe').innerText(), /1, 0/)
        await el('choice').selectOption({ index: 0 })
      }
      if (path === 'sonar') {
        await page.waitForSelector('#pair option', { state: 'attached' })
        assert.equal(await el('pair').locator('option').count(), 59)
        await el('mode').locator('button').last().click()
        assert.equal(await el('pair').locator('option').count(), 4)
        await el('mode').locator('button').first().click()
        await el('prev').click()
        await el('next').click()
        await el('plate').evaluate((i) => i.decode())
      }
      if (['voyages', 'seventh-arc'].includes(path)) {
        await page.waitForSelector('#track svg')
        await el('time').press('Home')
        await el('play').click()
        await page.waitForFunction(() => +document.getElementById('time').value > 0)
        await el('reset').click()
        if (path === 'seventh-arc') {
          assert.match(await el('checks').innerText(), /25 \/ 364/)
          await el('height').locator('button').last().click()
          assert.match(await el('checks').innerText(), /43 \/ 364/)
        }
      }
      if (path === 'diego-garcia') {
        await el('distance').press('End')
        await el('gap').locator('button').last().click()
        assert.match(await el('clock').innerText(), /02:42 to 03:07/)
      }
      if (path === 'field/trough.html') {
        await el('survey').selectOption({ index: 2 })
      }
      await page.evaluate(() => document.fonts.ready)
      const size = await page.evaluate(() => document.body.scrollWidth)
      console.log(width, path || 'home', size, errors)
      if (process.env.SHOTS)
        await page.screenshot({
          path: process.env.SHOTS + '/' + (path.replace('/', '_') || 'home') + '-' + width + '.png',
        })
      assert.ok(size <= width + 1, path + ' overflow')
      assert.deepEqual(errors, [])
    }
    await page.close()
  }
} finally {
  await browser.close()
}
