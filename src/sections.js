import chapters from './chapters.html?raw'
import { timing, drift } from './maps.js'
import { photos, sound } from './sensors.js'
import { byId as $, json } from './ui.js'

function sources(list) {
  const category = $('category'),
    search = $('search')
  const lookup = new Map(list.map((r) => [r.key, r.url]))
  document.querySelectorAll('[data-source]').forEach((a) => {
    a.href = lookup.get(a.dataset.source)
    a.target = '_blank'
    a.rel = 'noopener noreferrer'
  })
  for (const group of [...new Set(list.map((r) => r.group))].sort())
    category.add(new Option(group, group))
  let limit = 8
  function render() {
    const words = search.value.toLowerCase().trim().split(/\s+/)
    const selected = list.filter(
      (r) =>
        (!category.value || category.value === r.group) &&
        words.every((word) => Object.values(r).join(' ').toLowerCase().includes(word))
    )
    $('summary').textContent = selected.length + ' of ' + list.length
    $('results').replaceChildren()
    for (const row of selected.slice(0, limit)) {
      const a = document.createElement('a')
      a.target = '_blank'
      a.rel = 'noopener noreferrer'
      a.href = row.url
      a.innerHTML =
        '<span class="micro"></span><div><b></b><p></p></div><span aria-hidden="true">↗</span>'
      a.firstChild.textContent = row.group
      a.querySelector('b').textContent = row.title
      a.querySelector('p').textContent = row.why
      $('results').append(a)
    }
    if (!selected.length)
      $('results').textContent = 'No matching records. Try another term or clear the category filter.'
    $('more').hidden = selected.length <= limit
  }
  $('more').onclick = () => {
    limit += 12
    render()
  }
  search.oninput = category.onchange = () => {
    limit = 8
    render()
  }
  render()
}
function plates() {
  const d = $('zoom')
  document.querySelectorAll('[data-plate]').forEach(
    (b) =>
      (b.onclick = () => {
        const im = d.querySelector('img')
        im.src = '/media/' + b.dataset.plate + '.png'
        im.alt = b.textContent
        d.querySelector('p').textContent = b.textContent
        d.showModal()
      })
  )
  $('closeZoom').onclick = () => d.close()
  d.onclick = (e) => {
    if (e.target === d) d.close()
  }
}
export function mount(icons) {
  $('chapters').innerHTML = chapters
  json('sources')
    .then(sources)
    .catch(() => {
      $('results').innerHTML = '<a href="/notebook/#sources">Open the notebook bibliography</a>'
    })
  plates()
  const labs = {
    timing,
    sonar: async () => (await import('./sonar.js')).sonar(icons),
    imagery: photos,
    sound: () => sound(icons),
    drift: () => drift(icons),
  }
  const init = new IntersectionObserver(
    (entries) => {
      for (const e of entries)
        if (e.isIntersecting) {
          const section = e.target
          init.unobserve(section)
          labs[section.id]().catch((err) => {
            console.warn(section.id, err)
            if (section.id === 'sonar') {
              section.querySelector('figure').innerHTML =
                '<img class="fallback" src="/media/ping-U01.png" alt="Profile of the U01 soundings"><figcaption>This browser could not load the 3D viewer. <a href="/notebook/#sonar">Explore the six sonar grids and ping profiles</a></figcaption>'
              return
            }
            section.querySelector('figure').innerHTML =
              '<figcaption>Interactive view unavailable in this browser. <a href="/notebook/#' +
              section.id +
              '">Open the observations in the notebook ↗</a></figcaption>'
          })
        }
    },
    { rootMargin: '370px 0px' }
  )
  for (const id in labs) init.observe($(id))
}
