const { chromium } = require('playwright-core')
require('node:fs').mkdirSync('test-output', { recursive: true })
const { pathToFileURL } = require('url')
const { resolve } = require('path')
const assert = require('node:assert/strict')
;(async () => {
  const browser = await chromium.launch({
    executablePath:
      process.env.CHROME_PATH ||
      (process.platform === 'darwin'
        ? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
        : '/usr/bin/google-chrome'),
    headless: true,
    args: ['--no-first-run', '--no-default-browser-check'],
  })
  try {
    for (let [width, height] of [
      [1440, 980],
      [390, 844],
      [768, 1024],
      [340, 780],
    ]) {
      const ctx = await browser.newContext({
        viewport: { width, height },
        reducedMotion: 'reduce',
        deviceScaleFactor: 1,
        offline: true,
      })
      let p = await ctx.newPage(),
        errors = []
      p.setDefaultTimeout(15000)
      p.on('console', (m) => {
        if (m.type() === 'error') errors.push(m.text().substring(0, 150))
      })
      p.on('pageerror', (e) => errors.push(e.message))
      p.on('request', (r) => {
        if (/^https?:/.test(r.url())) errors.push('offline request ' + r.url().slice(0, 70))
      })
      await p.goto(pathToFileURL(resolve('.cache/mh370-atlas.html')).href, {
        waitUntil: 'load',
        timeout: 25000,
      })
      await p.waitForFunction(
        () =>
          document.getElementById('driftChart').dataset.rendered === '0-0-14' &&
          document.getElementById('earthCanvas').dataset.rendered === 'aqua-8 north'
      )
      await p.evaluate(async () => {
        let m = Array.from(document.querySelectorAll('img'))
        for (let e of m) e.loading = 'eager'
        await Promise.all(m.map((e) => e.decode()))
      })
      await p.waitForTimeout(160)
      const screen = async (name) =>
        p.screenshot({
          path: 'test-output/web-' + width + '-' + name + '.jpg',
          type: 'jpeg',
          quality: 86,
        })
      const scroll = async (id, adjust = 75) =>
        p.evaluate(
          ([id, amt]) =>
            window.scrollTo(0, scrollY + document.querySelector(id).getBoundingClientRect().top - amt),
          [id, adjust]
        )
      await p.waitForFunction(
        () =>
          [...document.querySelectorAll('audio')].length === 2 &&
          [...document.querySelectorAll('audio')].every((a) => a.readyState >= 1 && a.duration === 9)
      )
      await scroll('#listen', 105)
      await screen('acoustic')
      if (width < 730) {
        const small = p.locator('.frame.widescroll').filter({ has: p.locator('img[data-fig=imos]') })
        assert(await small.evaluate((el) => el.scrollWidth <= el.clientWidth + 1))
        const z = p.locator('#sound .plateZoom').nth(1)
        await z.click()
        assert(await small.evaluate((el) => el.scrollWidth >= 850 && el.scrollLeft > 100))
        await z.click()
        assert(await small.evaluate((el) => el.scrollWidth <= el.clientWidth + 1))
      }
      let signalCheck = await p.evaluate(async () => {
        let arr = []
        for (let a of document.querySelectorAll('.sound-pair audio')) {
          a.muted = true
          await a.play()
          await new Promise((res, rej) => {
            a.ontimeupdate = () => {
              if (a.currentTime > 0) res()
            }
            a.onerror = () => rej(a.error.message)
          })
          arr.push(a.currentTime > 0)
          a.pause()
          a.currentTime = 0
        }
        return arr
      })
      assert.deepEqual(signalCheck, [true, true])
      console.log('Audio verified', width, signalCheck)
      await p.evaluate(() => window.scrollTo(0, 0))

      if (width === 1440 || width === 390) {
        await screen('top')
        for (let [s, k] of [
          ['#gridSite', 'sonar'],
          ['#surfaceFrame', 'surface'],
          ['#driftModel', 'drift'],
          ['#timing', 'timing'],
        ]) {
          await scroll(s, width < 500 ? 100 : 104)
          await screen(k)
        }
      }
      let v = await p.evaluate(() => [
        document.documentElement.scrollWidth,
        innerWidth,
        document.querySelector('#speed').textContent,
        document.querySelector('#pointRead').innerText,
        document.querySelector('#buoyStats').innerText,
      ])
      console.log(width, v, errors)
      assert.equal(v[0], v[1])
      assert.equal(v[2], '2,952 km/h')
      assert(v[4].includes('101 km'))
      assert(v[3].includes('m mean horizontal error'))
      if (width === 1440 || width === 390) {
        await p.waitForFunction(() => document.getElementById('cutout').dataset.rendered === 'shadow-1')
        assert((await p.locator('#sampleDN').innerText()).includes('11,319 DN'))
        assert((await p.locator('#cutRead').innerText()).includes('0.6°'))
        await scroll('#samples', 100)
        await screen('samples')
        await p.click('#cutPrev')
        await p.click('#cutPrev')
        await p.waitForFunction(() => document.getElementById('cutout').dataset.rendered === 'shadow-18')
        assert((await p.locator('#sampleDN').innerText()).includes('11,342 DN'))
        for (let [k, ix, dn, num] of [
          ['drift', 58, '8,039', 300],
          ['open', 0, '11,993', 118],
          ['colvo', 0, '10,087', 62],
          ['shadow', 1, '11,319', 19],
        ]) {
          await p.selectOption('#cutGroup', k)
          await p.waitForFunction(
            (s) => document.getElementById('cutout').dataset.rendered === s,
            k + '-' + ix
          )
          assert((await p.locator('#sampleDN').innerText()).includes(dn + ' DN'))
          await p.locator('#cutIndex').fill(String(num - 1))
          await p.waitForFunction(
            (s) => document.getElementById('cutout').dataset.rendered === s,
            k + '-' + (num - 1)
          )
          await p.click('#cutNext')
          await p.waitForFunction(
            (s) => document.getElementById('cutout').dataset.rendered === s,
            k + '-0'
          )
          assert.equal(await p.evaluate(() => document.documentElement.scrollWidth), width)
        }
        await p.uncheck('#cutScale')
        await p.uncheck('#cutGuide')
        await p.focus('#cutout')
        await p.keyboard.press('ArrowRight')
        assert((await p.locator('#sampleDN').innerText()).includes('[101, 100]'))
        if (width === 1440) {
          let n = await p.evaluate(async () => {
            let n = 0
            for (let k of ['drift', 'open', 'shadow', 'colvo']) {
              document.getElementById('cutGroup').value = k
              document.getElementById('cutGroup').onchange()
              for (let a of D.chips[k]) {
                cutSlider.value = a.i
                await reviewChip()
                if (
                  cut.dataset.rendered !== k + '-' + a.i ||
                  !document
                    .getElementById('cutSource')
                    .href.startsWith('https://storage.googleapis.com') ||
                  document.getElementById('sampleDN').textContent.includes('No data')
                )
                  throw Error(k + ' ' + a.i)
                n++
              }
            }
            return n
          })
          assert.equal(n, 499)
          console.log('Cutouts checked', n)
        }
        for (let b of await p.locator('#sitePicker button').all()) await b.click()
        await p.locator('#locMode button').last().click()
        await scroll('#places', 74)
        await screen('source')
        await p.selectOption('#gridSite', 'cross')
        await p.click('#gridMode [data-k="pings"]')
        await p.waitForFunction(() =>
          document.getElementById('pointRead').innerText.includes('No accepted return')
        )
        await p.focus('#gridView')
        await p.keyboard.press('ArrowDown')
        for (const site of ['cross', 'bank', 'W19', 'W03', 'U01', 'U02']) {
          await p.selectOption('#gridSite', site)
          for (const mode of ['depth', 'pings', 'echo', 'relief']) {
            await p.click('#gridMode [data-k="' + mode + '"]')
            await p.waitForFunction(
              () =>
                document.getElementById('gridImg').complete &&
                document.getElementById('gridImg').naturalWidth > 0
            )
          }
        }
        for (let val of [375, 480]) {
          await p.locator('#witnessTime').fill(String(val))
          assert((await p.locator('#speed').innerText()).startsWith(val === 375 ? '3,644' : '1,380'))
        }
        for (let m of ['0', '1']) {
          await p.selectOption('#driftModel', m)
          for (let w = 0; w < 4; w++) {
            await p.selectOption('#wind', String(w))
            for (let j of [0, 5, 14]) {
              await p.locator('#driftDay').fill(String(j))
              await p.waitForFunction(
                (a) => document.getElementById('driftChart').dataset.rendered === a,
                m + '-' + w + '-' + j
              )
            }
          }
        }
        await scroll('#reefview', 105)
        await screen('reefview')
        await p.click('#viewColvo')
        await p.waitForFunction(() => document.getElementById('cutout').dataset.rendered === 'colvo-58')
        assert((await p.locator('#cutRead').innerText()).includes('0.4°'))
        assert((await p.locator('#buoyStats').innerText()).includes('647 km'))
        for (let k of ['full', 'upper', 'lower', 'C1', 'cross', 'bracket', 'arrow', 'north']) {
          await p.selectOption('#earthRegion', k)
          await p.waitForFunction(
            (v) => document.getElementById('earthCanvas').dataset.rendered.endsWith(' ' + v),
            k
          )
        }
        if (width === 1440) {
          for (let k of [
            'aqua',
            'terra',
            'aqua721',
            'terra721',
            'nir',
            'm11',
            'vis',
            'dnb',
            'ir0',
            'ir3',
            'ir6',
          ]) {
            await p.selectOption('#layer', k)
            for (let j = 8; j <= (k.startsWith('ir') ? 8 : 14); j++) {
              await p.click('#earthDay [data-k="' + j + '"]')
              let token = k.startsWith('ir') ? 'ir-' + k.slice(2) : k + '-' + j
              await p.waitForFunction(
                (v) => document.getElementById('earthCanvas').dataset.rendered === v,
                token + ' north'
              )
            }
          }
        }
        await p.check('#showAreas')
        await p.uncheck('#showAreas')
        await p.locator('details').evaluateAll((items) => items.forEach((d) => (d.open = true)))
        let links = await p.evaluate(() =>
          Array.from(document.querySelectorAll('a'))
            .filter((a) => !a.href.startsWith('https:') && !a.getAttribute('href').startsWith('#'))
            .map((a) => a.outerHTML.slice(0, 100))
        )
        console.log(
          'bad links',
          links,
          'expanded width',
          await p.evaluate(() => document.documentElement.scrollWidth),
          'errors',
          errors
        )
        assert.equal(links.length, 0)
        assert.equal(await p.evaluate(() => document.documentElement.scrollWidth), width)
      }
      assert.deepEqual(errors, [])
      await ctx.close()
    }
  } finally {
    await browser.close()
  }
})().catch((e) => {
  console.error(e.message, e.stack?.split('\n').slice(1, 4))
  process.exitCode = 1
})
