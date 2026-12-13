import { byId as $, json, request, binary, rounded, canvas2d, action } from './ui.js'
const amber = '#ffbe6b'
const cyan = '#82ebf7'
export async function photos() {
  const chips = await json('chips')
  const cache = {},
    frame = $('frame'),
    chip = $('chip'),
    group = $('group')
  let version = 0,
    n,
    pixels,
    x = 0,
    y = 0
  function inspect(a, b) {
    if (!pixels) return
    x = Math.max(0, Math.min(n - 1, Math.floor(a)))
    y = Math.max(0, Math.min(n - 1, Math.floor(b)))
    const dn = pixels[x + y * n]
    $('counts').textContent = '[' + x + ', ' + y + ']  ' + (dn ? rounded(dn) + ' DN' : 'No data')
  }
  async function display() {
    const ticket = ++version,
      key = group.value,
      i = +frame.value - 1,
      s = chips[key][i]
    $('frameNo').textContent = i + 1 + ' / ' + chips[key].length
    chip.setAttribute('aria-busy', 'true')
    cache[key] ??= binary('chip_' + key, Uint16Array)
    const data = await cache[key]
    if (ticket !== version) return
    n = s.anti !== undefined ? 201 : 101
    pixels = data.subarray(i * n * n, (i + 1) * n * n)
    const tmp = document.createElement('canvas')
    tmp.width = tmp.height = n
    const source = tmp.getContext('2d'),
      image = source.createImageData(n, n)
    for (const [j, dn] of pixels.entries()) {
      const a = dn ? ((dn - s.lo) / (s.hi - s.lo)) * 255 : 0
      image.data.fill(a, j * 4, j * 4 + 3)
      image.data[j * 4 + 3] = 255
    }
    source.putImageData(image, 0, 0)
    const side = (chip.width = chip.height = 804),
      c = chip.getContext('2d'),
      m = side / 2
    c.imageSmoothingEnabled = false
    c.drawImage(tmp, 0, 0, side, side)
    function stroke(col) {
      c.strokeStyle = '#020b13aa'
      c.lineWidth = 7
      c.stroke()
      c.strokeStyle = col
      c.lineWidth = 3.5
      c.stroke()
    }
    function ring(x, y, r, color) {
      c.beginPath()
      c.arc(x, y, r, 0, Math.PI * 2)
      stroke(color)
    }
    if ($('guides').checked) {
      ring(m, m, 33, amber)
      if (n === 201) {
        const a = (s.anti * Math.PI) / 180
        c.beginPath()
        c.moveTo(m + 38 * Math.sin(a), m - 38 * Math.cos(a))
        c.lineTo(m + 305 * Math.sin(a), m - 305 * Math.cos(a))
        c.setLineDash([12, 10])
        stroke(amber)
        c.setLineDash([])
        ring(m + s.dx * 4, m + s.dy * 4, 27, cyan)
      }
    }
    $('date').textContent = s.date
    $('location').textContent =
      Math.abs(s.lat).toFixed(4) + '°' + (s.lat >= 0 ? 'N' : 'S') + ' · ' + s.lon.toFixed(4) + '°E'
    $('aboutchip').textContent =
      n === 201
        ? 'The dark patch is ' +
          s.d +
          ' m from the peak, ' +
          s.diff +
          '° from the expected shadow direction.'
        : key === 'drift'
          ? s.model +
            ' trial ' +
            s.trial +
            '. ' +
            s.n +
            ' central peaks passed the filter. The circle marks a modeled position.'
          : (s.before ? 'Pre-flight control. ' : 'After the disappearance. ') +
            'The central group contains ' +
            s.area +
            ' pixels above the brightness threshold.'
    $('raw').href = chips.urls[s.src]
    inspect(n / 2, n / 2)
    chip.setAttribute('aria-busy', 'false')
    chip.dataset.frame = key + '-' + i
  }
  group.onchange = () => {
    frame.max = chips[group.value].length
    frame.value = group.value === 'shadow' ? 2 : 1
    display()
  }
  for (const [id, delta] of [
    ['prev', -1],
    ['next', 1],
  ])
    $(id).onclick = () => {
      frame.value = ((+frame.value - 1 + delta + Number(frame.max)) % frame.max) + 1
      display()
    }
  frame.oninput = $('guides').onchange = display
  chip.onpointermove = chip.onpointerdown = (e) => {
    const r = chip.getBoundingClientRect()
    inspect(((e.clientX - r.x) * n) / r.width, ((e.clientY - r.y) * n) / r.height)
  }
  chip.onkeydown = (e) => {
    const dirs = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowDown: [0, 1], ArrowUp: [0, -1] }
    if (Object.hasOwn(dirs, e.key)) {
      e.preventDefault()
      const [u, v] = dirs[e.key]
      inspect(x + u, y + v)
    }
  }
  await display()
}
export async function sound(icons) {
  const rows = [
    ['3250', 'Scott Reef', 171.027, '01:32:51'],
    ['3315', 'Perth Canyon', 224.623, '01:33:45'],
  ]
  const tracks = []
  for (const [id, place, peak, stamp] of rows) {
    const row = document.createElement('div')
    row.className = 'wave'
    row.innerHTML =
      '<div><button class="iconbtn" aria-label="Play ' +
      place +
      '"><i data-lucide="play"></i></button><b>' +
      place +
      '</b><span class="mono">' +
      stamp +
      '</span></div><div class="track"><canvas></canvas><input type="range" min="0" max="9" step=".01" value="0" aria-label="Seek ' +
      place +
      ' recording"><span></span></div>'
    $('waves').append(row)
    const btn = row.querySelector('button'),
      cv = row.querySelector('canvas'),
      slider = row.querySelector('input'),
      head = row.querySelector('.track span')
    const url = '/media/imos-' + id + '.wav',
      audio = new Audio(url)
    audio.volume = 0.28
    tracks.push(audio)
    const bytes = await (await request(url)).arrayBuffer()
    const samples = new Int16Array(bytes, 44)
    function draw() {
      const { w, h, c } = canvas2d(cv)
      const grad = c.createLinearGradient(0, 0, 0, h)
      grad.addColorStop(0, '#539fe6')
      grad.addColorStop(0.5, cyan)
      grad.addColorStop(1, '#539fe6')
      c.fillStyle = grad
      const bars = Math.floor(w / 2.6)
      for (let i = 0; i < bars; i++) {
        let max = 0
        for (let j = Math.floor((samples.length * i) / bars); j < ((i + 1) * samples.length) / bars; j++)
          max = Math.max(max, Math.abs(samples[j]))
        const tall = Math.max(1, (h * max) / 32768)
        c.fillRect((i * w) / bars, (h - tall) / 2, 1.5, tall)
      }
      c.fillStyle = '#ffbc6718'
      c.fillRect((w * (peak - 2.5)) / 270, 0, (w * 5) / 270, h)
      c.fillStyle = amber
      c.fillRect((w * peak) / 270, 0, 2, h)
    }
    function update() {
      const t = audio.currentTime
      slider.value = t
      head.style.left = (t / 9) * 100 + '%'
      $('clock').textContent =
        new Date(Date.UTC(2014, 2, 8, 1, 30, 0) + t * 30000).toISOString().slice(11, 19) + ' UTC'
    }
    audio.ontimeupdate = update
    audio.onplay = () => {
      action(btn, true, place, icons)
      update()
    }
    audio.onpause = () => action(btn, false, place, icons)
    btn.onclick = async () => {
      if (!audio.paused) return audio.pause()
      for (const a of tracks) if (a !== audio) a.pause()
      try {
        await audio.play()
      } catch {
        $('clock').innerHTML = '<a href="' + url + '">Open audio file</a>'
      }
    }
    slider.oninput = () => {
      for (const a of tracks) if (a !== audio) a.pause()
      audio.currentTime = +slider.value
      update()
    }
    new ResizeObserver(draw).observe(cv)
    draw()
  }
  icons()
  new IntersectionObserver((es) => {
    if (!es[0].isIntersecting) for (const a of tracks) a.pause()
  }).observe($('waves'))
}
