import * as T from 'three'
const rad = Math.PI / 180
const clamp = (v, a, b) => Math.max(a, Math.min(b, v))
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches
const vertexShader = `
  varying vec3 p;
  varying vec3 n;
  varying vec2 tex;
  void main() {
    p=(modelViewMatrix*vec4(position,1.)).xyz;
    n=normalMatrix*normal;
    tex=uv;
    gl_Position=projectionMatrix*vec4(p,1.);
  }`
// Colors in the prepared texture are display-referred. No renderer tone mapping.
const fragmentShader = `
  varying vec3 p;
  varying vec3 n;
  varying vec2 tex;
  uniform sampler2D world;
  void main(){
    vec3 N=normalize(n);
    float facing=max(dot(-normalize(p),N),0.);
    vec3 source=texture2D(world,tex).rgb;
    float sun=dot(normalize(vec3(-.6,.85,.54)),N);
    float illum=.25+.81*smoothstep(-.5,.85,sun);
    float city=smoothstep(.24,.89,source.r)*smoothstep(-.05,.18,source.r-source.b);
    vec3 sea=source*vec3(.81,.92,1.)*mix(illum,1.13,city);
    float haze=pow(1.-facing,3.);
    sea+=vec3(.05,.29,.54)*haze*clamp(sun+.55,.13,1.);
    sea+=vec3(.45,.81,1.)*pow(1.-facing,13.)*clamp(sun+.45,.15,1.);
    vec2 gridUV=tex*vec2(24.,12.);
    vec2 grid=abs(fract(gridUV+.5)-.5)/max(fwidth(gridUV),vec2(.00001));
    float line=1.-smoothstep(.02,.62,min(grid.x,grid.y));
    sea+=line*vec3(.11,.19,.22)*smoothstep(.05,.61,facing)*.58;
    gl_FragColor=vec4(sea,1.);
  }`

export function stars() {
  const field = document.createElement('canvas')
  document.querySelector('#stars').append(field)
  const draw = () => {
    const w = field.clientWidth,
      h = field.clientHeight
    field.width = w * 2
    field.height = h * 2
    const ctx = field.getContext('2d')
    let s = 4
    const rn = () => {
      s = (s * 16807) % 2147483647
      return s / 2147483647
    }
    for (let i = 0; i < (w * h) / 860; i++) {
      const x = rn() * w * 2,
        y = rn() * h * 2
      ctx.fillStyle =
        'rgba(201,225,255,' + (0.1 + rn() ** 3 * 0.63) * (0.23 + 0.77 * Math.min(1, x / w)) + ')'
      ctx.beginPath()
      ctx.arc(x, y, 0.42 + rn() ** 4 * 1.5, 0, 7)
      ctx.fill()
    }
  }
  new ResizeObserver(draw).observe(field)
  draw()
}

export async function globe() {
  const root = document.querySelector('.world'),
    canvas = root.querySelector('canvas'),
    overlay = root.querySelector('svg')
  const reset = document.querySelector('#home')
  const renderer = new T.WebGLRenderer({
    alpha: true,
    antialias: true,
    canvas,
    powerPreference: 'low-power',
  })
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(44, 1, 0.01, 15)
  const D = 2.72,
    earth = new T.Group()
  scene.add(earth)
  camera.position.z = D
  const [geo, texture] = await Promise.all([
    fetch('/data/geometry.json').then((r) => r.json()),
    new T.TextureLoader().loadAsync(
      renderer.capabilities.maxTextureSize < 7200 || innerWidth < 760
        ? '/media/earth-small.webp'
        : '/media/earth.webp'
    ),
  ])
  texture.anisotropy = Math.min(4, renderer.capabilities.getMaxAnisotropy())
  texture.wrapS = T.RepeatWrapping
  const surface = new T.Mesh(
    new T.SphereGeometry(1, 256, 160),
    new T.ShaderMaterial({ vertexShader, fragmentShader, uniforms: { world: { value: texture } } })
  )
  earth.add(surface)
  const home = [78, -6, 1]
  let [lon, lat, scale] = home,
    goal = [...home],
    w,
    h,
    frame = 0,
    pp = 0,
    last = 0
  // Every annotation is projected from a geographic coordinate. Hide far-side labels.
  function position([x, y]) {
    let a = (x - lon) * rad,
      b = y * rad,
      c = lat * rad
    const vx = Math.cos(b) * Math.sin(a),
      vz = Math.cos(b) * Math.cos(a)
    const vy = Math.sin(b) * Math.cos(c) - vz * Math.sin(c),
      z = vz * Math.cos(c) + Math.sin(b) * Math.sin(c)
    return [w / 2 + (pp * vx) / (D - z), h / 2 - (pp * vy) / (D - z), z > 1 / D]
  }
  function path(points, cls) {
    let d = '',
      draw = false
    for (const coord of points) {
      let [x, y, v] = position(coord)
      if (v) d += (draw ? 'L' : 'M') + x.toFixed(1) + ' ' + y.toFixed(1)
      draw = v
    }
    return '<path class="' + cls + '" d="' + d + '"/>'
  }
  function label(pt, msg, dx, dy, cls, showMarker = true) {
    const [x, y, v] = position(pt)
    if (!v || x < 0 || x > w || y < 0 || y > h) return ''
    const side = dx < 0 ? -1 : 1
    let out = '<g class="' + cls + '" transform="translate(' + x + ' ' + y + ')">'
    if (showMarker) {
      out +=
        '<path d="M0,0 l' +
        side * Math.min(Math.abs(dy), Math.abs(dx) * 0.68) +
        ',' +
        dy +
        ' H' +
        dx +
        '"/><circle r="4"/><circle class="halo" r="8"/>'
    }
    const anchor = dx === 0 ? 'middle' : dx < 0 ? 'end' : 'start'
    return (
      out +
      '<text x="' +
      (dx ? dx + side * 7 : 0) +
      '" y="' +
      (dy + 4) +
      '" text-anchor="' +
      anchor +
      '">' +
      msg +
      '</text></g>'
    )
  }
  function project() {
    const s = clamp(w / 785, 0.64, 1.25),
      arc = geo.logon.ring,
      line = geo.logon.trough.line
    let svg = path(arc, 'ringGlow') + path(arc, 'ring') + path(line, 'measure')
    const [x, y, vis] = position(line.at(-1))
    if (vis) svg += '<circle class="endpoint" cx="' + x + '" cy="' + y + '" r="3.4"/>'
    const [u, v, active] = position(line[33])
    if (active)
      svg +=
        '<g class="dim" transform="translate(' +
        u +
        ' ' +
        v +
        ') scale(' +
        (w < 520 ? 0.81 : 1) +
        ')"><rect x="-43" y="-11" rx="3" width="86" height="22"/><text text-anchor="middle" y="4">3,391 km</text></g>'
    svg += label([73.22, 1.298], 'Maldives', -58 * s, -27 * s, 'site')
    svg += path(
      [
        [73, -3],
        [74.5, -3],
        [74.5, -9],
        [73, -9],
        [73, -3],
      ],
      'study'
    )
    svg += label([74.5, -9], 'Chagos Trough', -53 * s, 29 * s, 'trough')
    const point = arc.reduce((prev, a) =>
      Math.hypot(a[0] - 106, a[1] - 11) < Math.hypot(prev[0] - 106, prev[1] - 11) ? a : prev
    )
    svg += label(point, '00:19 UTC ring', w < 540 ? -24 : 24 * s, w < 540 ? -47 : -32 * s, 'arc')
    if (w > 510) {
      for (const [p, name] of [
        [[77, 21], 'INDIA'],
        [[35, 7], 'AFRICA'],
        [[131, -24], 'AUSTRALIA'],
        [[64, -31], 'INDIAN OCEAN'],
      ]) {
        svg += label(p, name, 0, 0, 'country', false)
      }
    }
    overlay.innerHTML = svg
  }
  function render() {
    const r = Math.min(w * 0.435, h * 0.46) * scale
    root.style.setProperty('--diam', r * 2 + 'px')
    pp = r * Math.sqrt(D * D - 1)
    camera.fov = (2 * Math.atan(h / (2 * pp))) / rad
    camera.aspect = w / h
    camera.updateProjectionMatrix()
    // Three's sphere has Greenwich at +X and 90 E at -Z.
    earth.rotation.set(lat * rad, -Math.PI / 2 - lon * rad, 0, 'XYZ')
    renderer.render(scene, camera)
    project()
    document.querySelector('#minus').disabled = goal[2] <= 0.72
    document.querySelector('#plus').disabled = goal[2] >= 3
  }
  const resize = () => {
    w = root.clientWidth
    h = root.clientHeight
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
    renderer.setSize(w, h, false)
    render()
  }
  new ResizeObserver(resize).observe(root)
  resize()
  root.classList.add('ready')
  function tick(t) {
    let n = reduced ? 1 : 1 - Math.exp(-Math.min(64, t - last) / 85)
    last = t
    lon += (goal[0] - lon) * n
    lat += (goal[1] - lat) * n
    scale += (goal[2] - scale) * n
    render()
    frame =
      Math.abs(goal[0] - lon) + Math.abs(goal[1] - lat) + Math.abs(goal[2] - scale) > 0.0005
        ? requestAnimationFrame(tick)
        : 0
  }
  function change(x, y, z) {
    goal = [x, clamp(y, -80, 80), clamp(z, 0.72, 3)]
    if (!frame) {
      last = performance.now() - 12
      frame = requestAnimationFrame(tick)
    }
  }
  const zoom = (v) => change(goal[0], goal[1], goal[2] * v)
  reset.onclick = () => change(home[0] + 360 * Math.round((goal[0] - home[0]) / 360), home[1], 1)
  document.querySelector('#plus').onclick = () => zoom(1.32)
  document.querySelector('#minus').onclick = () => zoom(1 / 1.32)
  let drag = null
  root.onpointerdown = (e) => {
    if (!e.isPrimary) return
    drag = [e.clientX, e.clientY, lon, lat]
    root.setPointerCapture(e.pointerId)
  }
  root.onpointermove = (e) => {
    if (!drag || !e.isPrimary) return
    const speed = (D - 1) / pp / rad
    change(drag[2] - (e.clientX - drag[0]) * speed, drag[3] + (e.clientY - drag[1]) * speed, goal[2])
  }
  root.onlostpointercapture = () => (drag = null)
  root.onkeydown = (e) => {
    const commands = {
      ArrowLeft: () => change(goal[0] - 10, goal[1], goal[2]),
      ArrowRight: () => change(goal[0] + 10, goal[1], goal[2]),
      ArrowUp: () => change(goal[0], goal[1] + 8, goal[2]),
      ArrowDown: () => change(goal[0], goal[1] - 8, goal[2]),
      Home: reset.onclick,
      '+': () => zoom(1.2),
      '-': () => zoom(1 / 1.2),
    }
    if (Object.hasOwn(commands, e.key)) {
      e.preventDefault()
      commands[e.key]()
    }
  }
}
