import * as T from 'three'
import { byId as $, json, request, toggle, rounded, action } from './ui.js'

// Source rows are ordered by corrected ping time. Keep each sounding separate.
const N = 11
const clamp = (x, a, b) => Math.min(b, Math.max(a, x))
const clock = (t) => new Date((1586062800 + t) * 1000).toISOString().slice(11, 19)
const material = () =>
  new T.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    uniforms: { size: { value: 4 } },
    vertexShader: `
 attribute float value;
 uniform float size;
 varying vec3 tint;
 void main(){
  vec4 p=modelViewMatrix*vec4(position,1.);
  gl_Position=projectionMatrix*p;
  gl_PointSize=clamp(740./-p.z,.6,2.8)*size;
  vec3 deep=vec3(.15,.42,.92);
  vec3 mid=vec3(.22,.91,.99);
  vec3 high=vec3(1.,.66,.22);
  tint=mix(mix(deep,mid,smoothstep(0.,.52,value)),high,smoothstep(.51,1.,value));
 }`,
    fragmentShader: `
 varying vec3 tint;
 void main(){
  float d=length(gl_PointCoord-.5);
  if(d>.5)discard;
  float disc=1.-smoothstep(.22,.32,d);
  gl_FragColor=vec4(tint+vec3(.16)*disc,.8*disc+.2*(1.-smoothstep(.31,.5,d)));
 }`,
  })
export async function sonar(icons) {
  const canvas = $('points'),
    channel = $('channel'),
    stretch = $('stretch'),
    sweep = $('sweep')
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(39, 1, 1, 5000)
  const renderer = new T.WebGLRenderer({
    canvas,
    antialias: true,
    alpha: true,
    powerPreference: 'low-power',
  })
  const [stats, excluded, ...datasets] = await Promise.all([
    json('sites'),
    json('excluded'),
    ...['U01', 'U02'].map(
      async (id) => new Float32Array(await (await request('/data/' + id + '.bin')).arrayBuffer())
    ),
  ])
  const grid = new T.GridHelper(800, 16, 0x45698b, 0x315579)
  grid.material.transparent = true
  grid.material.opacity = 0.5
  grid.position.y = -45
  scene.add(grid)
  const points = new T.Points(new T.BufferGeometry(), material())
  scene.add(points)
  // Rejected records use a separate geometry. They can never enter the picking or statistics code.
  const rejected = new T.Points(
    new T.BufferGeometry(),
    new T.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      uniforms: { size: { value: 6 } },
      vertexShader: `uniform float size;
    void main(){
      vec4 p=modelViewMatrix*vec4(position,1.);
      gl_Position=projectionMatrix*p;
      gl_PointSize=clamp(740./-p.z,.75,2.)*size;
    }`,
      fragmentShader: `void main(){
      vec2 d=abs(gl_PointCoord-.5);
      if(abs(d.x-d.y)>.125) discard;
      gl_FragColor=vec4(1.,.41,.59,.91);
    }`,
    })
  )
  scene.add(rejected)
  const flags = $('rejected')
  const cloud = canvas.parentElement,
    expand = $('expand3')
  const enlarged = document.createElement('dialog')
  enlarged.className = 'enlarged'
  enlarged.setAttribute('aria-label', 'Expanded sonar viewer')
  document.body.append(enlarged)
  const parent = cloud.parentElement
  function fit(expanded) {
    expand.title = expanded ? 'Close expanded view' : 'Expand 3D view'
    expand.setAttribute('aria-label', expand.title)
    expand.innerHTML = expanded ? '<i data-lucide="x"></i>' : '<i data-lucide="maximize-2"></i>'
    icons()
    resize()
  }
  expand.onclick = () => {
    if (enlarged.open) {
      enlarged.close()
      return
    }
    parent.style.minHeight = parent.offsetHeight + 'px'
    enlarged.append(cloud)
    enlarged.showModal()
    fit(true)
  }
  enlarged.onclose = () => {
    parent.prepend(cloud)
    parent.style.minHeight = ''
    fit(false)
    expand.focus({ preventScroll: true })
  }
  // The gold circle is a 32 m horizontal measurement aperture at the reference plane.
  const loop = new T.LineLoop(
    new T.BufferGeometry().setFromPoints(
      Array.from(
        { length: 128 },
        (_, i) => new T.Vector3(Math.cos((i * Math.PI) / 64) * 32, 0, Math.sin((i * Math.PI) / 64) * 32)
      )
    ),
    new T.LineBasicMaterial({ color: 0xffcc76, transparent: true, opacity: 0.95, depthTest: false })
  )
  loop.renderOrder = 2
  scene.add(loop)
  const pick = new T.Mesh(new T.SphereGeometry(4, 12, 10), new T.MeshBasicMaterial({ color: 0xffffff }))
  pick.visible = false
  scene.add(pick)
  const ray = new T.Raycaster()
  ray.params.Points.threshold = 6
  let az,
    el,
    radius,
    base,
    site,
    arr,
    num,
    start,
    end,
    sel = -1,
    raf = 0,
    drag = null
  function render() {
    const r = base * radius
    camera.position.set(
      r * Math.sin(az) * Math.cos(el),
      r * Math.sin(el),
      r * Math.cos(az) * Math.cos(el)
    )
    camera.lookAt(0, 0, 0)
    renderer.render(scene, camera)
  }
  function home() {
    az = -0.52
    el = 0.58
    radius = 1
  }
  function resize() {
    const w = canvas.clientWidth,
      h = canvas.clientHeight
    camera.aspect = w / h
    camera.updateProjectionMatrix()
    base = clamp(995 / camera.aspect, 712, 1320)
    const ratio = Math.min(devicePixelRatio, 2)
    rejected.material.uniforms.size.value = ratio * clamp(w / 116, 5.5, 9)
    renderer.setPixelRatio(ratio)
    renderer.setSize(w, h, false)
    points.material.uniforms.size.value = ratio * clamp(w / 116, 4.4, 9.5)
    render()
  }
  function position() {
    const a = points.geometry.attributes.position
    const z = +stretch.value
    $('ratio').textContent = z + '×'
    for (let i = 0; i < num; i++) a.setXYZ(i, arr[i * N], arr[i * N + 3] * z, -arr[i * N + 1])
    const coords = rejected.geometry.attributes.position
    excluded[site].forEach(([x, y, rise], i) => coords.setXYZ(i, x, rise * z, -y))
    coords.needsUpdate = true
    rejected.geometry.computeBoundingSphere()
    a.needsUpdate = true
    points.geometry.computeBoundingSphere()
    if (sel >= 0) pick.position.fromBufferAttribute(a, sel)
  }
  function color() {
    const type = channel.value,
      value = points.geometry.attributes.value
    for (let i = 0; i < num; i++) {
      const k = i * N
      value.setX(
        i,
        type === 'rise'
          ? (arr[k + 3] + 8) / 19
          : type === 'echo'
            ? (arr[k + 4] + 40) / 32
            : (arr[k + 10] - start) / (end - start)
      )
    }
    value.needsUpdate = true
    $('colorScale').textContent = {
      rise: '≤ −8 m   →   ≥ +11 m',
      echo: '≤ −40 dB  →  ≥ −8 dB',
      ping: 'Earliest  →  Latest',
    }[type]
  }
  function inspect(i) {
    sel = i
    pick.visible = i >= 0
    if (sel < 0) {
      $('readpoint').textContent = rounded(num) + ' soundings  ·  310 m radius'
      return
    }
    pick.position.fromBufferAttribute(points.geometry.attributes.position, i)
    const k = i * N
    $('readpoint').innerHTML =
      'File ' +
      arr[k + 9] +
      ' · Ping ' +
      arr[k + 6] +
      ' · Beam ' +
      arr[k + 7] +
      '<br>Depth ' +
      arr[k + 2].toFixed(1) +
      ' m · ' +
      arr[k + 4] +
      ' dB<br>Horizontal uncertainty ' +
      arr[k + 5].toFixed(1) +
      ' m'
  }
  function reveal() {
    const t = start + ((end - start) * Number(sweep.value)) / 1000
    let count = 0
    while (count < num && arr[count * N + 10] <= t + 0.0001) count++
    points.geometry.setDrawRange(0, count)
    rejected.visible = flags.checked
    $('excludedNo').hidden = !flags.checked
    if (flags.checked) {
      let gone = 0
      while (gone < excluded[site].length && excluded[site][gone][3] <= t + 0.001) gone++
      rejected.geometry.setDrawRange(0, gone)
      $('excludedNo').textContent = '× ' + gone + ' rejected'
    }
    if (sel >= count) inspect(-1)
    $('acquired').textContent = clock(t) + ' UTC'
    if (sel < 0)
      $('readpoint').textContent = rounded(count) + ' / ' + rounded(num) + ' soundings · 310 m radius'
    render()
  }
  function stop() {
    if (raf) {
      cancelAnimationFrame(raf)
      raf = 0
      action($('replay'), false, 'sonar pass', icons)
    }
  }
  function load(id) {
    stop()
    site = id
    sel = -1
    pick.visible = false
    arr = datasets[id === 'U01' ? 0 : 1]
    num = arr.length / N
    start = arr[10]
    end = arr.at(-1)
    const m = stats[site]
    $('coords').textContent = m.lat.toFixed(5) + '°N   ' + m.lon.toFixed(5) + '°E'
    $('values').innerHTML = [
      [m.n_core + ' returns', m.n_pings + ' ping records'],
      [rounded(m.median_depth_m) + ' m', 'Median depth'],
      ['+' + m.median_height_m.toFixed(1) + ' m', 'Median rise'],
      ['+' + m.delta_db_same_angle + ' dB', 'Same-angle contrast'],
    ]
      .map(([n, s]) => '<div><b>' + n + '</b><span>' + s + '</span></div>')
      .join('')
    rejected.geometry.dispose()
    rejected.geometry = new T.BufferGeometry()
    rejected.geometry.setAttribute(
      'position',
      new T.BufferAttribute(new Float32Array(excluded[site].length * 3), 3)
    )
    points.geometry.dispose()
    points.geometry = new T.BufferGeometry()
    for (const [key, d] of [
      ['position', 3],
      ['value', 1],
    ])
      points.geometry.setAttribute(key, new T.BufferAttribute(new Float32Array(num * d), d))
    sweep.value = 1000
    position()
    color()
    reveal()
    canvas.dataset.site = id
  }
  function zoom(f) {
    radius = clamp(radius * f, 0.23, 2.2)
    render()
  }
  home()
  resize()
  load('U01')
  toggle('sites', load)
  new ResizeObserver(resize).observe(canvas)
  $('replay').onclick = () => {
    if (raf) return stop()
    if (+sweep.value === 1000) sweep.value = 0
    const t0 = performance.now() - Number(sweep.value) * 9
    function advance(now) {
      sweep.value = Math.min((now - t0) / 9, 1000)
      reveal()
      if (+sweep.value < 1000) raf = requestAnimationFrame(advance)
      else stop()
    }
    action($('replay'), true, 'sonar pass', icons)
    raf = requestAnimationFrame(advance)
  }
  new IntersectionObserver((es) => {
    if (!es[0].isIntersecting) stop()
  }).observe(canvas)
  sweep.oninput = () => {
    stop()
    reveal()
  }
  flags.onchange = reveal
  channel.onchange = () => {
    color()
    render()
  }
  stretch.oninput = () => {
    position()
    render()
  }
  $('in3').onclick = () => zoom(0.78)
  $('out3').onclick = () => zoom(1 / 0.78)
  $('reset3').onclick = () => {
    stop()
    home()
    inspect(-1)
    flags.checked = false
    stretch.value = 3
    position()
    sweep.value = 1000
    channel.value = 'rise'
    color()
    reveal()
  }
  canvas.onpointerdown = (e) => {
    if (!e.isPrimary) return
    drag = { x: e.clientX, y: e.clientY, az, el }
    canvas.setPointerCapture(e.pointerId)
  }
  canvas.onpointermove = (e) => {
    if (!drag || !e.isPrimary) return
    az = drag.az - (e.clientX - drag.x) / 155
    el = clamp(drag.el + (e.clientY - drag.y) / 170, 0.04, 1.55)
    render()
  }
  canvas.onpointerup = (e) => {
    if (!drag || !e.isPrimary) return
    if (Math.hypot(e.clientX - drag.x, e.clientY - drag.y) < 5) {
      const rect = canvas.getBoundingClientRect()
      const a = new T.Vector2(
        (2 * (e.clientX - rect.x)) / rect.width - 1,
        1 - (2 * (e.clientY - rect.y)) / rect.height
      )
      ray.setFromCamera(a, camera)
      ray.params.Points.threshold = (base * radius * 7) / canvas.clientHeight
      const hits = ray
        .intersectObject(points)
        .sort((a, b) => a.distanceToRay / a.distance - b.distanceToRay / b.distance)
      inspect(hits[0]?.index ?? -1)
      render()
    }
    drag = null
  }
  canvas.onlostpointercapture = () => (drag = null)
  canvas.onkeydown = (e) => {
    const cmds = {
      ArrowLeft: () => (az -= 0.15),
      ArrowRight: () => (az += 0.15),
      ArrowUp: () => (el += 0.1),
      ArrowDown: () => (el -= 0.1),
      Home: $('reset3').onclick,
      '+': () => zoom(0.8),
      '-': () => zoom(1.25),
      Enter: () => inspect((sel + 1) % points.geometry.drawRange.count),
    }
    if (Object.hasOwn(cmds, e.key)) {
      e.preventDefault()
      cmds[e.key]()
      el = clamp(el, 0.04, 1.55)
      render()
    }
  }
}
