import {
  createIcons,
  ArrowDown,
  ArrowUpRight,
  Move,
  Menu,
  Minus,
  Plus,
  RotateCcw,
  FileText,
  X,
  ArrowRight,
  Play,
  Pause,
  Search,
  ChevronLeft,
  ChevronRight,
  Maximize2,
  Download,
  ExternalLink,
  Check,
  ArrowUp,
  Volume2,
} from 'lucide'
import { globe, stars } from './earth.js'
import { mount } from './sections.js'
const $ = (id) => document.getElementById(id)
const line = (arr) =>
  '<path d="M' + arr.map(([x, y]) => x.toFixed(1) + ' ' + y.toFixed(1)).join(' L') + '"/>'
const sequence = (n, f) => Array.from({ length: n }, (_, i) => f(i)).join('')
function diagram(i) {
  const draw = [
    () =>
      '<circle cx="30" cy="27" r="22"/><ellipse cx="30" cy="27" rx="11" ry="22"/><path d="M8 27h44M11 17q19 5 38 0M11 37q19-5 38 0"/><ellipse cx="30" cy="27" rx="30" ry="9" transform="rotate(-35 30 27)" stroke="#ffbe6a"/><circle cx="49" cy="9" r="2.3" fill="#ffbe6a"/>',
    () =>
      sequence(11, (i) =>
        line(
          Array.from({ length: 41 }, (_, n) => [
            n * 1.46,
            24 +
              i * 2 +
              Math.sin(n * 0.24 + i * 0.3) * 2 -
              18 * Math.exp(-(((n - 24 + i * 0.5) / 5.2) ** 2)) -
              6 * Math.exp(-(((n - 11) / 4) ** 2)),
          ])
        )
      ),
    () =>
      '<g transform="translate(30,26) rotate(-30)"><rect x="-7" y="-10" width="14" height="20" rx="2"/><path d="M-7 0h-21m35 0h21M0 10v5m-7 1q7-4 14 0m-7 0v5m-5 1q5 3 10 0m-14 3q9 6 18 0M0-10v-7"/><circle cy="-18" r="2" fill="#ffbe6a"/><path d="M-28-6h17V6h-17ZM11-6h17V6H11ZM-22-6V6m5-12V6M17-6V6m5-12V6"/></g>',
    () =>
      sequence(32, (n) => {
        const a =
          2 +
          (0.5 + 0.5 * Math.sin(n * 3.4 + 1)) * 18 * Math.exp(-(((n - 13) / 9) ** 2)) +
          Math.sin(n * 1.24) * 3 +
          4 * Math.exp(-(((n - 23) / 5) ** 2))
        return '<path d="M' + n * 1.85 + ' ' + (27 - a) + 'v' + a * 2 + '"/>'
      }),
    () =>
      sequence(10, (i) =>
        line(
          Array.from({ length: 32 }, (_, n) => [
            1.85 * n,
            17 + 2.45 * i + 7.5 * Math.sin(n * 0.2 + i * 0.18) + 1.55 * Math.cos(n * 0.35),
          ])
        )
      ),
  ]
  return (
    '<svg viewBox="0 0 60 54" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1" stroke-linecap="round">' +
    draw[i]() +
    '</svg>'
  )
}
const labels = ['Signal timing', 'Sonar', 'Imagery', 'Acoustics', 'Drift']
const ids = ['timing', 'sonar', 'imagery', 'sound', 'drift']
$('rail').innerHTML = ids
  .map(
    (k, i) =>
      '<a href="#' +
      k +
      '">' +
      diagram(i) +
      '<div><span class="rno">0' +
      (i + 1) +
      '</span>' +
      labels[i] +
      '</div></a>'
  )
  .join('')
stars()
const icons = () =>
  createIcons({
    icons: {
      ArrowDown,
      ArrowUpRight,
      Move,
      Menu,
      Minus,
      Plus,
      RotateCcw,
      FileText,
      X,
      ArrowRight,
      Play,
      Pause,
      Search,
      ChevronLeft,
      ChevronRight,
      Maximize2,
      Download,
      ExternalLink,
      Check,
      ArrowUp,
      Volume2,
    },
  })
mount(icons)
icons()
globe().catch((e) => {
  console.warn('Static globe view', e.message)
  $('planet').innerHTML =
    '<img class="poster" src="/media/globe.webp" alt="The mapped trough lies 3,391 km from the final signal ring."><a href="#timing" class="hint">View the timing map ↓</a>'
})
$('menu').onclick = () => {
  let open = document.querySelector('nav').classList.toggle('open')
  $('menu').setAttribute('aria-expanded', String(open))
}
document.addEventListener('click', (e) => {
  if (!e.target.closest('#menu')) {
    document.querySelector('nav').classList.remove('open')
    $('menu').setAttribute('aria-expanded', 'false')
  }
})
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && $('menu').getAttribute('aria-expanded') === 'true') $('menu').click()
})
const nav = Array.from(document.querySelectorAll('nav a[href^="#"]'))
function active() {
  let index = 0
  nav.slice(1).forEach((a, i) => {
    if ($(a.hash.slice(1))?.getBoundingClientRect().top < 180) index = i + 1
  })
  nav.forEach((a, i) => {
    a.classList.toggle('selected', index === i)
    if (index === i) a.setAttribute('aria-current', 'location')
    else a.removeAttribute('aria-current')
  })
}
addEventListener('scroll', active, { passive: true })
active()
if (location.hash && $(location.hash.slice(1)))
  requestAnimationFrame(() => $(location.hash.slice(1)).scrollIntoView({ behavior: 'instant' }))
