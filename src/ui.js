export const byId = (id) => document.getElementById(id)
export async function request(url) {
  const response = await fetch(url)
  if (!response.ok) throw new Error(url + ' ' + response.status)
  return response
}
export const json = async (id) => (await request('/data/' + id + '.json')).json()
export async function binary(id, Type) {
  const r = await request('/data/' + id + '.bin')
  return new Type(
    await new Response(r.body.pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()
  )
}
export function toggle(id, callback) {
  const buttons = byId(id).querySelectorAll('button')
  for (const b of buttons)
    b.onclick = () => {
      for (const n of buttons) n.setAttribute('aria-pressed', String(n === b))
      callback(b.dataset.key)
    }
}
export function action(b, playing, what, icons) {
  b.innerHTML = '<i data-lucide="' + (playing ? 'pause' : 'play') + '"></i>'
  b.setAttribute('aria-label', (playing ? 'Pause ' : 'Play ') + what)
  icons()
}
export const rounded = (x) => Math.round(x).toLocaleString('en-US')
export function canvas2d(canvas) {
  const { clientWidth: w, clientHeight: h } = canvas,
    dpr = Math.min(devicePixelRatio, 2)
  canvas.width = w * dpr
  canvas.height = h * dpr
  const c = canvas.getContext('2d')
  c.scale(dpr, dpr)
  return { w, h, c }
}
