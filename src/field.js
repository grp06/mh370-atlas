const $ = (id) => document.getElementById(id)
const get = async (key) => {
  const res = await fetch('/field/' + key + '.json')
  if (!res.ok) throw Error('Missing data: ' + key)
  return res.json()
}
const pick = (name, change) => {
  const buttons = Array.from($(name).querySelectorAll('button'))
  buttons.forEach(
    (b, i) =>
      (b.onclick = () => {
        buttons.forEach((other, j) => other.setAttribute('aria-pressed', String(i === j)))
        change(i)
      })
  )
}
function slider(max, initial, update, step = 1) {
  const input = $('time')
  input.max = max
  let timer
  function stop() {
    clearInterval(timer)
    timer = null
    $('play').textContent = 'Play'
  }
  function set(value) {
    input.value = value
    update(+value)
  }
  input.oninput = () => {
    stop()
    update(+input.value)
  }
  $('reset').onclick = () => {
    stop()
    set(initial)
  }
  $('play').onclick = () => {
    if (timer) {
      stop()
      return
    }
    if (+input.value === max) set(0)
    $('play').textContent = 'Pause'
    timer = setInterval(() => {
      set(Math.min(max, +input.value + step))
      if (+input.value >= max) stop()
    }, 100)
  }
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) stop()
  })
  set(initial)
}
async function sumatra() {
  const keys = await Promise.all(Array.from({ length: 6 }, (_, i) => get('light-' + i)))
  let x = 15,
    y = 15
  function render() {
    const both = [keys[0], keys[1 + $('choice').selectedIndex]]
    both.forEach((p, i) => {
      const c = $('light' + i).getContext('2d')
      p.values.forEach((v, j) => {
        const a = Math.round(255 * Math.min(1, Math.max(0, (v - 0.05) / 1.01)))
        c.fillStyle = v === null ? '#184774' : 'rgb(' + a + ',' + a + ',' + a + ')'
        c.fillRect(10 * (j % 31), 10 * Math.floor(j / 31), 10, 10)
      })
      c.strokeStyle = '#ffb65d'
      c.lineWidth = 2
      c.strokeRect(10 * x - 1, 10 * y - 1, 12, 12)
      const d =
        p.day.slice(6) +
        ' ' +
        ['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][
          +p.day.slice(4, 6)
        ] +
        ' ' +
        p.day.slice(0, 4)
      $('label' + i).textContent = (i === 0 ? 'A · ' : both[i] === keys[1] ? 'B · ' : '') + d
      $('peak' + i).textContent = p.lat.toFixed(4) + '° N, ' + p.lon.toFixed(4) + '° E'
    })
    $('probe').textContent =
      'Offset (' +
      (x - 15) +
      ', ' +
      (y - 15) +
      ')   ·   ' +
      both.map((p) => p.values[y * 31 + x]?.toFixed(4) ?? 'missing').join('   /   ')
  }
  for (const id of ['light0', 'light1']) {
    const el = $(id)
    el.onpointermove = el.onpointerdown = (ev) => {
      const r = el.getBoundingClientRect()
      x = Math.min(30, Math.max(0, Math.floor((31 * (ev.clientX - r.left)) / r.width)))
      y = Math.min(30, Math.max(0, Math.floor((31 * (ev.clientY - r.top)) / r.height)))
      render()
    }
    el.onkeydown = (ev) => {
      if (!ev.key.startsWith('Arrow')) return
      ev.preventDefault()
      x = Math.min(30, Math.max(0, x + (ev.key === 'ArrowRight') - (ev.key === 'ArrowLeft')))
      y = Math.min(30, Math.max(0, y + (ev.key === 'ArrowDown') - (ev.key === 'ArrowUp')))
      render()
    }
  }
  $('choice').onchange = () => {
    x = y = 15
    render()
  }
  render()
}
async function sonar() {
  const notes = await get('sonar')
  const sel = $('pair'),
    image = $('plate')
  let controls = false
  function change() {
    const j = sel.selectedIndex
    const file = controls ? 'controls' : 'sonar-' + Math.floor(j / 6)
    const offset = controls ? j : j % 6
    image.src = '/field/' + file + '.png'
    image.style.transform = 'translateY(-' + (100 * offset) / (controls ? 5 : j >= 54 ? 5 : 6) + '%)'
    image.parentElement.style.aspectRatio = controls ? '518 / 266.8' : '609 / 216'
    image.alt = controls
      ? 'Known wreck ' + sel.value + ' in the archive. Black space means no paired image.'
      : notes[j][0] + ' in two sonar layers and a regional depth grid'
    $('full').href = image.src
    $('note').textContent = controls
      ? 'Known shipwreck · ' +
        sel.value +
        ' · Deep tow on the left. ' +
        (j === 3 ? 'No AUV image on this sheet.' : 'AUV on the right.')
      : notes[j][2]
  }
  function show(index) {
    controls = !!index
    const labels = controls
      ? ['GA805', 'GA1164', 'GA1168', 'GA1229']
      : notes.map(([key, tag]) => key + ' · ' + tag)
    sel.replaceChildren(...labels.map((t) => new Option(t)))
    sel.selectedIndex = controls ? 0 : 2
    change()
  }
  $('prev').onclick = () => {
    sel.selectedIndex = (sel.selectedIndex + sel.length - 1) % sel.length
    change()
  }
  $('next').onclick = () => {
    sel.selectedIndex = (sel.selectedIndex + 1) % sel.length
    change()
  }
  sel.onchange = change
  pick('mode', show)
  show(0)
}
const line = (points, color, width = 2) =>
  '<polyline fill="none" stroke="' +
  color +
  '" stroke-width="' +
  width +
  '" points="' +
  points.map((p) => p.join(',')).join(' ') +
  '"/>'
const dot = (p, color, r = 5, fill = '#0b1724') =>
  '<circle cx="' +
  p[0] +
  '" cy="' +
  p[1] +
  '" r="' +
  r +
  '" fill="' +
  fill +
  '" stroke="' +
  color +
  '" stroke-width="2"/>'
const label = (x, y, t, c = '#b6cbd7') =>
  '<text x="' + x + '" y="' + y + '" fill="' + c + '">' + t + '</text>'
const svg = (body, h, alt) =>
  '<svg viewBox="0 0 540 ' + h + '" role="img" aria-label="' + alt + '">' + body + '</svg>'
const amber = '#ffba69',
  sea = '#7ee2e6',
  ink = '#f0eee9',
  rule = '#2b414d'
const clock = (t) => new Date(t).toISOString().slice(11, 19)
async function voyages() {
  const data = await get('isabu')
  const path = data.points.map(([, lon, lat]) => [54 + 310 * (lon - 73), 20 + 260 * (-lat - 8)])
  const profile = data.points.map(([, , , depth, km]) => [
    54 + (465 * km) / data.km,
    294 + 0.047 * (depth - 4000),
  ])
  let bg = ''
  for (const y of [5000, 4000, 3000]) {
    const h = 294 + 0.047 * (y - 4000)
    bg +=
      line(
        [
          [54, h],
          [519, h],
        ],
        rule,
        1
      ) + label(2, h + 5, y)
  }
  bg += label(55, 18, '73° E') + label(434, 18, '74.5° E') + label(9, 42, '8° S') + label(9, 202, '9° S')
  const xy = path.map(([x, y]) => [x, 34 + (y - 20) * 0.62])
  for (const y of [34, 115, 196])
    bg += line(
      [
        [54, y],
        [519, y],
      ],
      rule,
      1
    )
  for (const x of [54, 209, 364, 519])
    bg += line(
      [
        [x, 34],
        [x, 196],
      ],
      rule,
      1
    )
  bg += line(xy, sea, 3) + line(profile, sea, 2)
  for (let i = 1; i < data.points.length; i++)
    if (Math.min(data.points[i][3], data.points[i - 1][3]) >= 5000) {
      bg += line(xy.slice(i - 1, i + 1), amber, 4) + line(profile.slice(i - 1, i + 1), amber, 3)
    }
  bg += label(54, 232, 'Modeled depth · m') + label(54, 380, '0 km') + label(441, 380, '182 km')
  slider(
    data.points.length - 1,
    Math.floor(data.points.length * 0.23),
    (i) => {
      const [t, , , d, k] = data.points[i]
      const now = new Date(Date.parse(data.first) + t * 1000)
      $('readout').textContent =
        now.getUTCDate() +
        ' Apr · ' +
        clock(+now) +
        ' UTC · ' +
        k.toFixed(1) +
        ' km · ' +
        d.toLocaleString('en-US') +
        ' m'
      $('track').innerHTML = svg(
        bg +
          dot(xy[i], ink, 6, amber) +
          line(
            [
              [profile[i][0], 248],
              [profile[i][0], 359],
            ],
            ink,
            1
          ) +
          dot(profile[i], ink, 5, amber),
        392,
        'Isabu crossing southwest with the corresponding grid profile'
      )
    },
    3
  )
}
async function ships() {
  const d = await get('ships')
  let alt = 0,
    minute = 180
  const xy = ([lon, lat]) => [40 + (lon - 88.5) * 44, 25 + (-lat - 29.5) * 36]
  const t0 = Date.parse('2014-03-08T00:19:29.416Z')
  function render() {
    const seconds = (minute - 180) * 60,
      t = t0 + 1000 * seconds
    let graph = ''
    for (const y of [-30, -32, -34, -36, -38])
      graph += line([xy([88.5, y]), xy([99.3, y])], rule, 1) + label(0, xy([88.5, y])[1] + 5, -y + '°S')
    for (const x of [90, 92, 94, 96, 98]) graph += label(xy([x, -29.5])[0] - 18, 18, x + '°E')
    graph += line(d[alt].ring.map(xy), amber, 2)
    const stats = []
    d.tracks.forEach((track, i) => {
      const name = ['Stella', 'Seaheritage'][i]
      const dots = track.obs.map(([, x, y]) => xy([x, y]))
      graph += line(dots, sea) + dots.map((p) => dot(p, sea, 3)).join('')
      const times = [...track.obs, [0, ...track.estimate]].sort((a, b) => a[0] - b[0])
      const j = times.findIndex(([u]) => u >= seconds)
      const a = times[j - 1],
        b = times[j],
        f = (seconds - a[0]) / (b[0] - a[0])
      const p = xy([a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])])
      graph += dot(p, ink, 6, sea) + label(i ? 383 : 60, i ? 142 : 260, name, ink)
      stats.push(name + ' ' + track.gaps[alt ? 1 : 0].toFixed(2) + ' km')
    })
    graph += label(177, 166, 'Final arc', amber)
    $('track').innerHTML = svg(
      graph,
      356,
      'Reported and estimated ship positions along the southern arc'
    )
    $('readout').textContent =
      new Date(t).getUTCDate() +
      ' Mar · ' +
      clock(t) +
      ' UTC · ' +
      (seconds
        ? Math.abs(seconds / 60) + ' min ' + (seconds < 0 ? 'before' : 'after')
        : 'Final exchange')
    const others = d[alt].counts.filter((_, i) => i !== 66)
    $('checks').innerHTML =
      '<b>Estimated distance to the arc at 00:19 UTC</b><br>' +
      stats.join(' · ') +
      '<p>At least two tracks within 10 km on <strong>' +
      others.filter((n) => n >= 2).length +
      ' / 364</strong> other dates.</p>'
  }
  pick('height', (i) => {
    alt = i * 10000
    render()
  })
  slider(
    360,
    180,
    (i) => {
      minute = i
      render()
    },
    3
  )
}
function sound() {
  let index = 0
  function update() {
    const start = [12935, 11220, 9720][index]
    const bar = document.querySelector('.gapbar')
    bar.lastElementChild.style.left = start / 144 + '%'
    bar.lastElementChild.style.width = (index ? 1500 : 1465) / 144 + '%'
    $('clock').textContent =
      ['03:35:35 to 04:00', '03:07 to 03:32', '02:42 to 03:07'][index] +
      ' UTC · ' +
      Math.round((start - 1169.416) / 60) +
      ' min after signal'
    const km = +$('distance').value
    const s = 1169.416 + km / 1.5
    bar.querySelector('b').style.left = s / 144 + '%'
    $('km').textContent = km + ' km'
    $('arrival').textContent =
      'Illustrative arrival at ' +
      clock(s * 1000) +
      ' UTC, about ' +
      Math.round((start - s) / 60) +
      ' min before the gap.'
  }
  pick('gap', (i) => {
    index = i
    update()
  })
  $('distance').oninput = update
  update()
}
const init = { sumatra, sonar, voyages, 'seventh-arc': ships, 'diego-garcia': sound }[
  document.body.dataset.study
]
if (init)
  Promise.resolve()
    .then(init)
    .catch((err) => {
      $('viewer').textContent =
        'The interactive data could not load. Reload this page or use the source links below.'
      console.error(err)
    })
