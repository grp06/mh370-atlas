import { byId as $, json, binary, request, action, toggle, canvas2d, rounded } from './ui.js'
const amber = '#ffbb62'
let texture
async function basemap() {
  if (!texture) {
    const image = new Image()
    image.src = innerWidth < 760 ? '/media/earth-small.webp' : '/media/earth.webp'
    texture = image
      .decode()
      .then(() => image)
      .catch(() => null)
  }
  return texture
}
function chart(canvas, world, [west, east, south, north], step) {
  const { c, w, h } = canvas2d(canvas)
  const x = (a) => (w * (a - west)) / (east - west),
    y = (b) => (h * (north - b)) / (north - south)
  c.fillStyle = '#0c2137'
  c.fillRect(0, 0, w, h)
  if (world) {
    const dx = world.width / 360,
      dy = world.height / 180
    c.globalAlpha = 0.52
    c.drawImage(
      world,
      (west + 180) * dx,
      (90 - north) * dy,
      (east - west) * dx,
      (north - south) * dy,
      0,
      0,
      w,
      h
    )
    c.globalAlpha = 1
  }
  const line = (coords, color, width = 1, dashes = []) => {
    c.strokeStyle = color
    c.lineWidth = width
    c.setLineDash(dashes)
    c.beginPath()
    let first = true
    for (const pair of coords) {
      if (!pair) {
        first = true
        continue
      }
      c[first ? 'moveTo' : 'lineTo'](x(pair[0]), y(pair[1]))
      first = false
    }
    c.stroke()
    c.setLineDash([])
  }
  const dot = ([a, b], color, r = 3, halo = false) => {
    c.fillStyle = color
    c.beginPath()
    c.arc(x(a), y(b), r, 0, 7)
    c.fill()
    if (halo) {
      c.beginPath()
      c.arc(x(a), y(b), r + 4, 0, 7)
      c.strokeStyle = color
      c.lineWidth = 1
      c.stroke()
    }
  }
  const label = (v, a, b, color = '#d6deea', anchor = 'center', sz = 11, bold = false) => {
    c.font = bold ? '670 ' + sz + 'px Manrope' : '400 ' + sz + 'px Plex'
    c.textAlign = anchor
    c.lineWidth = 3
    c.strokeStyle = '#040c16c9'
    c.lineJoin = 'round'
    c.strokeText(v, x(a), y(b))
    c.fillStyle = color
    c.fillText(v, x(a), y(b))
  }
  for (let j = Math.ceil(west / step) * step; j < east; j += step) {
    line(
      [
        [j, south],
        [j, north],
      ],
      '#bdddfd25',
      0.8
    )
    if (j < east - step * 0.2 && j > west + step * 0.6)
      label(j + '°E', j, south + (north - south) * 0.026, '#b1c4d8', 'center', w < 420 ? 9 : 10)
  }
  for (let j = Math.ceil(south / step) * step; j < north; j += step) {
    line(
      [
        [west, j],
        [east, j],
      ],
      '#bdddfd25',
      0.8
    )
    if (j > south + step * 0.4 && j < north - step * 0.4)
      label(
        Math.abs(j) + '°' + (j > 0 ? 'N' : j < 0 ? 'S' : ''),
        west + (east - west) * 0.017,
        j + 0.015 * (north - south),
        '#b1c4d8',
        'left',
        w < 420 ? 9 : 10
      )
  }
  return { w, h, c, x, y, line, dot, label }
}
export async function timing() {
  const [geo, world] = await Promise.all([json('geometry'), basemap()])
  let key = 'logon'
  const names = { trough: 'Trough boundary', sonar: 'Earlier X', witness: 'Kudahuvadhoo' }
  const notes = {
    trough:
      'The rectangle follows the Marine Regions gazetteer. The dashed line is the shortest surface path from its southeast corner to the ring.',
    sonar:
      'This is the approximate X on the earlier public map. The ship’s sonar return U01 lies 3.6 km away from the X.',
    witness:
      'This is Kudahuvadhoo, where residents reported a low-flying aircraft. The report did not identify its registration.',
  }
  function draw() {
    const place = $('place').value,
      selected = geo[key][place]
    const { line, dot, label, w, x, y, c } = chart($('rangeMap'), world, [31, 133, -46, 30], 15)
    const box = [
      [73, -3],
      [74.5, -3],
      [74.5, -9],
      [73, -9],
      [73, -3],
    ]
    c.fillStyle = '#ffb65d77'
    c.fillRect(x(73), y(-3), x(74.5) - x(73), y(-9) - y(-3))
    line(box, amber, 1.2)
    c.shadowColor = amber
    c.shadowBlur = 7
    line(geo[key].ring, amber, 1.8)
    c.shadowBlur = 0
    line(selected.line, '#fffffc', 1.6, [4, 4])
    dot(selected.line[0], '#fff', 3.5, true)
    dot(selected.line.at(-1), amber, 3.4, true)
    const [a, b] = selected.line[0]
    label(names[place], a - 3, b + 2, '#fff', 'right', w < 430 ? 11 : 13, true)
    label('INDIA', 80, 19)
    if (w > 460) label('AUSTRALIA', 122, -27)
    label('INDIAN OCEAN', 66, -32, '#aabed2', 'center', w < 430 ? 9 : 11)
    $('km').textContent = rounded(selected.km) + ' km'
    $('first').textContent = names[place]
    $('ringTime').textContent = (key === 'logon' ? '00:19' : '00:11') + ' UTC ring'
    $('rangeExplain').textContent = notes[place]
  }
  toggle('ringChoice', (k) => {
    key = k
    draw()
  })
  $('place').onchange = draw
  new ResizeObserver(draw).observe($('rangeMap'))
  draw()
}
export async function drift(icons) {
  const [floats, buoys, world] = await Promise.all([
    binary('floats', Int16Array),
    request('/media/drifters.json').then((r) => r.json()),
    basemap(),
  ])
  const colors = [amber, '#62e5ea', '#bb9bf7', '#9ce893']
  const canvas = $('ocean'),
    slider = $('day'),
    button = $('animate')
  let model = 0,
    timer
  function draw() {
    const { dot, line, label, w } = chart(canvas, world, [56, 80, -10, 6], 5)
    const day = +slider.value,
      wind = +$('wind').value
    function position(t, j) {
      const start = (model * 18 + t) * 2 * 1936 + j,
        a = floats[start],
        b = floats[start + 1936]
      return a === -32768 || b === -32768 ? null : [70 + a * 0.001, b * 0.001]
    }
    for (const [region, color] of colors.entries()) {
      for (let i = 0; i < 121; i++) {
        const j = region * 484 + wind * 121 + i
        const trail = Array.from({ length: day + 1 }, (_, t) => position(t, j))
        line(trail, color + '34', 0.75)
        if (trail.at(-1)) dot(trail.at(-1), color + 'c9', w < 440 ? 1.3 : 1.9)
      }
    }
    const name = ['GLORYS', 'GlobCurrent'][model],
      errors = {}
    for (const track of buoys.filter((b) => b.model === name)) {
      const south = track.id === '101668',
        data = track.track.filter((s) => s[0] <= day)
      errors[south ? 'south' : 'north'] = rounded(data.at(-1)[6])
      for (const i of [3, 1]) {
        const path = data.map((a) => [a[i], a[i + 1]]),
          fg = i === 3 ? '#ff91c0' : '#fff'
        line(path, fg, 2, i === 3 ? [5, 4] : [])
        dot(path.at(-1), fg, 3.2, true)
      }
      label(
        south ? 'Southern buoy' : 'Northern buoy',
        south ? 73 : 73.5,
        south ? -8.4 : 3.15,
        '#fff',
        'right',
        w < 460 ? 10 : 12,
        true
      )
    }
    $('stamp').textContent = day + 8 + ' Mar 2014'
    $('errors').textContent =
      name +
      ' buoy position error on day ' +
      day +
      ' · North ' +
      errors.north +
      ' km · South ' +
      errors.south +
      ' km.'
  }
  function pause() {
    if (timer) {
      clearInterval(timer)
      timer = null
      action(button, false, 'drift', icons)
    }
  }
  button.onclick = () => {
    if (timer) return pause()
    if (+slider.value === 14) slider.value = 0
    draw()
    action(button, true, 'drift', icons)
    timer = setInterval(() => {
      slider.stepUp()
      draw()
      if (+slider.value === 14) pause()
    }, 540)
  }
  slider.oninput = () => {
    pause()
    draw()
  }
  toggle('models', (k) => {
    model = +k
    draw()
  })
  $('wind').onchange = draw
  new ResizeObserver(draw).observe(canvas)
  new IntersectionObserver((es) => {
    if (!es[0].isIntersecting) pause()
  }).observe(canvas)
  draw()
}
