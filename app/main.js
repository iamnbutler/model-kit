import { PreviewQueue, inspect, measure, readModel, stateVariants } from './viewer.js'
import { jsonFile } from './files.js'
import { categories, indexCatalog } from './search.js'
import { modal } from './modal.js'
import { panel } from './panel.js'

const $ = (selector) => document.querySelector(selector)
const $$ = (selector) => document.querySelectorAll(selector)
const pressed = (el, value) => el.setAttribute('aria-pressed', String(value))
function label(el, title, icon) {
  el.title = title
  el.setAttribute('aria-label', title)
  if (icon) el.querySelector('use').setAttribute('href', '#i-' + icon)
}
function bytes(value) {
  if (!Number.isFinite(value)) return ''
  const unit = value >= 1e9 ? 3 : value >= 1e6 ? 2 : value >= 1000 ? 1 : 0
  const count = value / 1000 ** unit
  return Number(count.toFixed(count < 10 ? 2 : 1)) + ' ' + ['B', 'KB', 'MB', 'GB'][unit]
}
function warn(message = '', retry) {
  const box = $('#warning')
  box.textContent = message
  box.hidden = !message
  if (retry) {
    const button = document.createElement('button')
    button.textContent = 'Try again'
    button.onclick = retry
    box.append(button)
  }
}
let timer
function notice(message) {
  $('#notice').textContent = message
  $('#notice').hidden = false
  clearTimeout(timer)
  timer = setTimeout(() => {
    $('#notice').hidden = true
  }, 3600)
}
function preference(name, fallback) {
  try {
    return JSON.parse(localStorage.getItem('models.' + name)) ?? fallback
  } catch {
    return fallback
  }
}
function savePreference(name, value) {
  try {
    localStorage.setItem('models.' + name, JSON.stringify(value))
  } catch {
    notice('Browser storage is unavailable. This change will last until you reload.')
  }
}

const shelves = { models: 'Models', assemblies: 'Assemblies', scenes: 'Scenes', favorites: 'Favorites' }
const shelf = (m) => m.scope
const kindName = (m) => m.kind[0].toUpperCase() + m.kind.slice(1)
function sourceLabel(model) {
  const inputs = model.sourcedInputs || []
  if (!inputs.length) return model.origin === 'original' ? '' : 'Sourced'
  return 'Sourced ' + inputs.join(' + ')
}
const warned = (model) => !!model?.cost && model.cost.level !== 'none'
const scales = { small: 'Small props', medium: 'Medium props', large: 'Large objects', building: 'Buildings' }
function costSummary(item) {
  if (!warned(item)) return ''
  const { level, triangleLevel, fileLevel } = item.cost
  const tris = triangleLevel !== 'none'
  const file = fileLevel !== 'none'
  const amount = [tris && item.triangles.toLocaleString() + ' triangles', file && bytes(item.sizeBytes) + ' GLB']
    .filter(Boolean)
    .join(' · ')
  return (level === 'red' ? 'High cost' : 'Review size') + ' · ' + amount
}
function budgetText(item) {
  const { tier, triangleThresholds, byteThresholds } = item.cost
  const limits = (i) => triangleThresholds[i].toLocaleString() + ' triangles or ' + bytes(byteThresholds[i])
  return (
    scales[tier] +
    ' show yellow at ' +
    limits(0) +
    ' and red at ' +
    limits(1) +
    '. File size measures the download. Check visual detail at the intended camera distance.'
  )
}
function costIcon(item, prefix = '') {
  const icon = $('#cost-icon').content.firstElementChild.cloneNode(true)
  icon.dataset.level = item.cost.level
  icon.querySelector('use').setAttribute('href', '#i-cost-' + item.cost.level)
  const label = prefix + costSummary(item)
  icon.setAttribute('aria-label', label)
  icon.title = label + '\n' + budgetText(item)
  return icon
}
function showCost(model, switching) {
  const box = $('#budget')
  if (!switching) box.open = false
  box.hidden = !warned(model)
  if (box.hidden) return
  box.dataset.level = model.cost.level
  const icon = costIcon(model)
  icon.setAttribute('aria-hidden', 'true')
  box.querySelector('summary').replaceChildren(icon, document.createTextNode(costSummary(model)))
  box.querySelector('p').textContent = budgetText(model)
}
const controls = { models: $('#all'), assemblies: $('#assemblies'), scenes: $('#scenes'), favorites: $('#favorites') }
const collator = new Intl.Collator('en', { numeric: true, sensitivity: 'base' })
const favorites = new Set(preference('favorites', []))
const previews = new PreviewQueue($('#results'))
const cards = new Map()
const families = new Map()
const search = $('#search')
const order = $('#sort')
const help = $('#help')
const compact = matchMedia('(max-width: 799px)')
let records = [],
  results = [],
  trail = [],
  selected,
  view,
  loading,
  mounted,
  returning,
  scrollBefore = 0
let scope, category, section, libraryQuery, ready = false
const sorts = {
  featured: 'Featured',
  newest: 'Last updated (newest)',
  oldest: 'Last updated (oldest)',
  name: 'Name',
  category: 'Category',
  most: 'Most triangles',
  fewest: 'Fewest triangles',
  largest: 'Largest file',
  smallest: 'Smallest file',
}
let ranks = null, resultState = null, resultCost = null, findMatches
// The home sidebar is a shortcut to the model categories.
function onShelf(m, name = scope) {
  if (name === 'favorites') return favorites.has(m.id)
  return shelf(m) === (name === 'home' ? 'models' : name)
}
const belongsTo = (m, name) => m.category === name || m.alsoIn?.includes(name)

const filterDialog = $('#shade')
const filters = $('#filters')
const menu = $('#menu')
const pageDescription = $('meta[name="description"]')
const baseDescription = pageDescription.content
function pageInfo(title, description) {
  document.title = title ? title + ' — Model Kit' : 'Model Kit'
  pageDescription.content = description || baseDescription
}
const openHelp = modal(help, $$('[data-help]'))
const openDrawer = modal(filterDialog, [menu])
function showHelp(trigger) {
  openHelp(trigger)
  help.scrollTop = 0
}
for (const el of $$('[data-help]')) el.onclick = () => showHelp(el)
function drawer(open = false) {
  if (open && compact.matches) {
    menu.setAttribute('aria-expanded', 'true')
    openDrawer(menu)
  } else if (filterDialog.open) filterDialog.close()
}
filterDialog.onclose = () => {
  menu.setAttribute('aria-expanded', 'false')
  if (compact.matches && !selected && document.activeElement === document.body) menu.focus()
}
menu.onclick = () => drawer(true)
$('#close-filters').onclick = () => drawer()
function compactLayout() {
  drawer()
  if (compact.matches) filterDialog.append(filters)
  else filterDialog.after(filters)
}
compact.onchange = compactLayout
compactLayout()
$('#skip-results').onclick = (event) => {
  event.preventDefault()
  focusResults()
}
function focusResults() {
  const target = $('#home:not([hidden]) a') || $('#assets a') || $('#empty button:not([hidden])') || $('#results')
  target.focus()
}

function layout(list) {
  $('#browse').classList.toggle('list', list)
  pressed($('#list'), list)
  pressed($('#grid'), !list)
}
for (const id of ['grid', 'list'])
  $('#' + id).onclick = () => {
    layout(id === 'list')
    savePreference('layout', id)
  }
layout(preference('layout', 'grid') === 'list')

let stateViews = new Map()
const firstRows = new Map()
const lod = $('#lod')
function lodName(level, count) {
  const number = 'LOD ' + level
  if (count > 3) return number
  return number + ' · ' + (level === 0 ? 'High' : level === count - 1 ? 'Low' : 'Medium')
}

// Compare the endpoints, not their indices. A two-stop Low is never
// a three-stop Medium. If the destination lacks that step, show High.
function matchingLevel(model, levels) {
  if (model.levels.length === levels.length) return model.level
  if (model.level > 0 && model.level === model.levels.length - 1) return levels.length - 1
  return 0
}

// Some original names say only "Close", even on rows that now select
// several files. Describe the choice independently of its current LOD.
const nearNames = {
  'coast-headland-scrub': 'Foliage',
  'coast-lemon-tree': 'Free growing',
  'coast-limestone-bluff': 'Crag',
  'coast-saloon-car': 'Shades out',
  'lb-worn-doorstone': 'Dry',
}
function variantName(model, file) {
  if (model.id === 'lb-split-ash') return file.name.replace(' at close range', '')
  if (model.id === 'lb-bough-teapot') return file.id === 'dresser' ? 'With lid' : 'Open'
  if (file.id === 'near' && Object.hasOwn(nearNames, model.id)) return nearNames[model.id]
  if (['Close', 'Close view'].includes(file.name) && !file.animated && model.states.some((s) => s.animated))
    return 'Still'
  return file.name
}
const detail = panel('lod', lod, notice, () => ({
  level: selected.level,
  levels: selected.levels.map((file, index) => ({
    name: lodName(index, selected.levels.length),
    title: file.description,
    size: file.triangles.toLocaleString() + ' triangles\n' + bytes(file.sizeBytes),
  })),
  select: (level) => selectState(selected.levels[level]),
}))
const routeKey = (item) => item.id + (item.state && item.state !== item.defaultState ? '/' + item.state : '')
const downloadName = (item) => item.id + (item.state ? '-' + item.state : '')
const trailIndex = () => trail.findIndex((item) => item.id === selected?.id)

function trailFor(model) {
  // A related entry can be outside the grid. Restore the filtered order on return.
  return results.some((item) => item.id === model.id)
    ? results
    : records.filter((item) => shelf(item) === shelf(model))
}

function prepare(data, early = false) {
  if (!Array.isArray(data)) throw new Error('Invalid kit catalog')
  const previous = stateViews
  if (!early) stateViews = new Map()
  for (const [index, item] of data.entries()) {
    // Reuse the first page only while each entry is unchanged.
    const old = firstRows.get(item.id)
    if (early) firstRows.set(item.id, { item, source: JSON.stringify(item) })
    else if (old && old.source === JSON.stringify(item)) {
      data[index] = old.item
      for (const state of item.states || []) {
        const key = item.id + '/' + state.id
        stateViews.set(key, previous.get(key))
      }
      continue
    }
    if (!item.states) continue
    const variants = stateVariants(item)
    for (const levels of variants) {
      const variant = variantName(item, levels[0])
      for (const [level, option] of levels.entries()) {
        const { id: state, name, ...fields } = option
        const view = state === item.defaultState ? item : { ...item, thumbnail: null, ...fields, state }
        view.variants = variants
        view.levels = levels
        view.level = level
        view.stateName = levels.length === 1
          ? variant
          : (variants.length > 1 ? variant + ' · ' : '') + lodName(level, levels.length)
        stateViews.set(item.id + '/' + state, view)
      }
    }
  }
  if (!early) firstRows.clear()
  const byId = new Map(data.map((r) => [r.id, r]))
  for (const item of data) {
    if (!item.parts) continue
    const resolve = ({ id, state }) => state ? stateViews.get(id + '/' + state) : byId.get(id)
    item.resolvePart = resolve
    // Alternate records were copied before the full component index existed.
    for (const choice of item.states || []) {
      stateViews.get(item.id + '/' + choice.id).resolvePart = resolve
    }
  }
  return data
}
function state(icon, heading, body, button, action) {
  const box = $('#empty')
  box.querySelector('use').setAttribute('href', '#i-' + icon)
  box.querySelector('h2').textContent = heading
  box.querySelector('p').textContent = body
  const cta = box.querySelector('button')
  cta.textContent = button
  cta.onclick = action
  cta.hidden = !button
  box.hidden = false
}
function facet(container, value, name, onselect) {
  const button = document.createElement('button')
  button.dataset.value = value
  button.title = name
  const text = document.createElement('span'),
    count = document.createElement('span')
  text.className = 'label'
  text.textContent = name
  count.className = 'total'
  button.append(text, count)
  button.onclick = () => {
    onselect()
    render()
  }
  container.append(button)
}
function sidebar() {
  const base = records.filter((m) => onShelf(m))
  const names = [...new Set(base.flatMap(categories))].sort(collator.compare)
  if (!names.includes(category)) category = ''
  hasStates = base.some(rules.stateful) || !!choices.stateful
  $('#categories').replaceChildren()
  names.forEach((name) => {
    facet($('#categories'), name, name, () => {
      if (scope === 'home') scope = 'models'
      category = category === name ? '' : name
      section = ''
    })
  })
}

// Keep the complete set of sections available while searches and filters
// narrow their counts. Reuse the controls so keyboard focus stays put.
function showSections(filtered) {
  const bar = $('#sections')
  const names = new Set()
  if (category) {
    for (const item of records)
      if (onShelf(item) && belongsTo(item, category) && item.section) names.add(item.section)
  }
  if (!names.has(section)) section = ''
  bar.hidden = !names.size
  if (bar.hidden) return
  const options = ['', ...[...names].sort(collator.compare)]
  const buttons = bar.children
  if (buttons.length !== options.length || options.some((name, i) => name !== buttons[i].dataset.value)) {
    bar.replaceChildren()
    for (const name of options) {
      facet(bar, name, name || 'All', () => {
        section = name
      })
    }
  }
  for (const button of buttons) {
    const name = button.dataset.value
    pressed(button, section === name)
    button.querySelector('.total').textContent = filtered.filter(
      item => belongsTo(item, category) && (!name || item.section === name)
    ).length
  }
}

// Apply these rules to the same state views used for the cards and sorting.
// Match all selected subjects, visible materials and visual styles.
const filterToggle = $('#filter-toggle')
let hasStates, filterData
const choices = {}
const facets = ['tag', 'material', 'style'].map(key => ({
  key, field: key + 's', name: key[0].toUpperCase() + key.slice(1) + 's',
  selected: new Set(),
}))
const selections = () => facets.flatMap(facet => [...facet.selected].map(value => ({ facet, value })))
function toggleFacet(facet, value) {
  if (facet.selected.has(value)) facet.selected.delete(value)
  else facet.selected.add(value)
  render()
}
const rules = {
  origin: (m, value) => (m.origin === 'original' ? 'original' : 'sourced') === value,
  animated: (m) => m.animated,
  stateful: (m) => m.states?.length > 1,
  max_triangles: (m, max) => Number.isFinite(m.triangles) && m.triangles <= max,
  max_bytes: (m, max) => Number.isFinite(m.sizeBytes) && m.sizeBytes <= max,
}
const limits = {
  max_triangles: [500, 1_000, 3_000, 6_000, 8_000, 20_000, 50_000],
  max_bytes: [50_000, 100_000, 250_000, 500_000, 1e6, 2e6, 3e6, 6e6, 12e6],
}
const allowed = { origin: ['original', 'sourced'], animated: ['1'], stateful: ['1'], ...limits }
function readLibraryQuery() {
  libraryQuery = location.search
  const params = new URLSearchParams(libraryQuery)
  const requested = params.get('scope')
  scope = !libraryQuery ? 'home' : Object.hasOwn(shelves, requested) ? requested : 'models'
  category = params.get('category') || ''
  section = params.get('section') || ''
  search.value = params.get('q') || ''
  order.value = Object.hasOwn(sorts, params.get('sort')) ? params.get('sort') : 'featured'
  resetChoices()
  for (const { key, selected } of facets) for (const term of params.getAll(key)) selected.add(term)
  for (const [name, values] of Object.entries(allowed)) {
    const value = params.get(name)
    if (values.some((v) => String(v) === value)) choices[name] = value
  }
}
readLibraryQuery()

function resetChoices() {
  for (const key of Object.keys(choices)) delete choices[key]
  for (const { selected } of facets) selected.clear()
}
function matchingView(item, active) {
  function fits(view) {
    const level = view.cost?.level || 'none'
    if (resultCost && (resultCost === 'any' ? level === 'none' : level !== resultCost)) return false
    return active.every(([name, value]) => rules[name](view, value))
  }
  if (fits(item)) return item
  // Animated may choose a clip on another state. Apply every limit to that same file.
  if (!resultState && active.some(([name]) => name === 'animated')) {
    for (const state of item.states || []) {
      const view = stateViews.get(item.id + '/' + state.id)
      if (fits(view)) return view
    }
  }
}

// Only compute option counts while the panel is open. Keep the canonical
// filters here, independent of React, so links also work before first use.
const filtersPanel = panel('filter', filterToggle, notice, () => {
  const { candidates, matches, active } = filterData
  const counts = {}
  for (const [name, values] of Object.entries(allowed)) {
    const base = active.filter(([key]) => key !== name)
    const count = (filters) => candidates.filter((m) => matchingView(m, filters)).length
    counts[name] = { '': count(base) }
    for (const value of values) counts[name][value] = count([...base, [name, value]])
  }
  const groups = facets.map(facet => {
    const options = new Map()
    for (const m of matches)
      for (const term of m[facet.field]) options.set(term, (options.get(term) || 0) + 1)
    for (const term of facet.selected) if (!options.has(term)) options.set(term, 0)
    return { name: facet.name, options, selected: new Set(facet.selected), toggle: value => toggleFacet(facet, value) }
  })
  return {
    groups, counts, hasStates, limits, choices, bytes, collator,
    total: matches.length,
    canClear: !!(active.length || selections().length || category || search.value),
    clear: clearFilters,
    change(name, value) {
      if (value) choices[name] = value
      else delete choices[name]
      render()
    },
  }
})

function updateChoices(candidates, matches, active) {
  filterData = { candidates, matches, active }
  filtersPanel.update()
  const applied = selections()
  const total = active.length + applied.length
  $('#applied').hidden = !applied.length
  $('#applied').replaceChildren(...applied.map(({ facet, value }) => {
    const button = document.createElement('button')
    button.textContent = facet.name.slice(0, -1) + ' · ' + value + ' ×'
    label(button, 'Remove ' + facet.key + ' ' + value)
    button.onclick = () => {
      toggleFacet(facet, value)
      filterToggle.focus({ preventScroll: true })
    }
    return button
  }))
  filterToggle.disabled = false
  filterToggle.classList.toggle('filtered', total > 0)
  label(filterToggle, total ? 'Filters, ' + total + ' active' : 'Filters')
  if (total) {
    const summary = applied.map(({ facet, value }) => facet.key + ' ' + value)
    for (const [name, value] of active) {
      if (name === 'max_triangles') summary.push('≤ ' + Number(value).toLocaleString() + ' triangles')
      else if (name === 'max_bytes') summary.push('≤ ' + bytes(Number(value)))
      else if (name === 'origin') summary.push(value)
      else summary.push(name === 'animated' ? 'animated GLB' : 'multiple states')
    }
    filterToggle.title += '\n' + summary.join(' · ')
  }
  return total
}

function star(button, model) {
  const saved = favorites.has(model.id)
  pressed(button, saved)
  label(button, saved ? 'Remove ' + model.name + ' from favorites' : 'Add ' + model.name + ' to favorites')
}
function toggleStar(model) {
  if (favorites.has(model.id)) favorites.delete(model.id)
  else favorites.add(model.id)
  savePreference('favorites', [...favorites])
  if (selected) {
    star($('#save'), selected)
    const galleryButton = cards.get(model.id)?.querySelector('button.star')
    if (galleryButton) star(galleryButton, selected)
  } else if (scope === 'favorites') {
    const active = cards.get(model.id)?.contains(document.activeElement)
    const index = results.indexOf(model)
    sidebar()
    render(false)
    if (active) {
      const sibling = results[index] || results.at(-1)
      if (sibling) cards.get(sibling.id).querySelector('button.star').focus()
      else focusResults()
    }
  } else {
    star(cards.get(model.id).querySelector('.star'), model)
    if (ready) $('#favorites .total').textContent = records.filter(
      (m) => favorites.has(m.id) && (!ranks || ranks.has(m.id))
    ).length
  }
}
function stateLabel(model) {
  if (!model.states) return ''
  if (resultState || choices.animated) return model.stateName
  return model.variants.length > 1 ? model.variants.length + ' states' : ''
}
function moreExpensiveState(model) {
  if (resultState || choices.animated || !model.states) return
  const costlier = model.states.find((s) => s.cost?.level === 'red') || model.states.find(warned)
  if (costlier && (!warned(model) || (costlier.cost.level === 'red' && model.cost.level === 'yellow')))
    return stateViews.get(model.id + '/' + costlier.id)
}
function describeCard(model, link) {
  const alternate = moreExpensiveState(model)
  const otherCost = alternate ? alternate.stateName + ' ' + costSummary(alternate) : ''
  link.title = model.name
  link.setAttribute(
    'aria-label',
    [
      model.name,
      ...categories(model),
      model.section,
      shelves[shelf(model)],
      sourceLabel(model),
      costSummary(model),
      stateLabel(model),
      otherCost,
    ]
      .filter(Boolean)
      .join(', ')
  )
}

function showSource(badge, model) {
  const attribution = sourceLabel(model)
  badge.hidden = !attribution
  if (!attribution) return
  const geometry = model.sourcedInputs?.includes('model')
  badge.querySelector('use').setAttribute('href', geometry ? '#i-source-mesh' : '#i-source-layers')
  badge.setAttribute('aria-label', attribution)
  badge.title = attribution + ' · ' + model.credit
}

function familyButton(el, model, count) {
  const previous = el.querySelector('.variants')
  if (!count) return previous?.remove()
  const title = count > 1 ? count + ' variants' : 'Variants'
  if (previous) {
    previous.textContent = title
    return
  }
  const variants = document.createElement('button')
  variants.className = 'variants'
  variants.textContent = title
  variants.title = 'Show every variant of ' + model.name
  variants.onclick = () => {
    search.value = 'family:' + model.family
    queryIndex()
    focusResults()
  }
  el.append(variants)
}

function openCard(event) {
  if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
  event.preventDefault()
  history.pushState({ fromLibrary: true }, '', event.currentTarget.hash)
  route()
}

// Collection links work as ordinary URLs, including open-in-new-tab.
// In this tab, share the loaded catalog and preserve Back across home visits.
const homeLink = $('#home-link')
const collections = [...$$('#collections a')].map(link => {
  const params = new URL(link.href).searchParams
  link.querySelector('span').append($('#collection-info').content.cloneNode(true))
  return { link, count: link.querySelector('small'), category: params.get('category'), shelf: params.get('scope') || 'models' }
})
function openCollection(event) {
  if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
  event.preventDefault()
  const link = event.currentTarget
  if (location.href !== link.href) history.pushState(null, '', link.href)
  restoreLibrary()
  $('#results').focus({ preventScroll: true })
}
homeLink.onclick = openCollection
for (const { link } of collections) link.onclick = openCollection
function restoreLibrary() {
  filtersPanel.close()
  sortPanel.close()
  readLibraryQuery()
  if (ready) sidebar()
  queryIndex()
}
function showHome() {
  const home = scope === 'home'
  $('#home').hidden = !home
  $('.toolbar').hidden = home
  homeLink.setAttribute('aria-current', home ? 'page' : 'false')
  list.setAttribute('aria-labelledby', home ? 'featured-title' : 'heading')
  if (!home || !ready) return
  for (const { category, shelf, count } of collections) {
    const total = records.filter(m => onShelf(m, shelf) && (!category || belongsTo(m, category))).length
    count.textContent = total.toLocaleString()
  }
}
// A short, varied selection of individual files and complete compositions.
const highlights = [
  'lb-canal-houseboat', 'witch-hollow', 'vale-field-strawberry', 'lb-wisteria-arbour',
  'striped-hot-air-balloon', 'tw-lattice-pie', 'stargazers-roof', 'tw-sage-chair',
  'lb-alpine-pass', 'tw-tripod-telescope', 'lb-mixed-wildflowers', 'tw-rose-bow-hat',
  'window-table-carriage', 'tw-cherry-blossom-print', 'vale-pocket-watch', 'coast-steam-engine',
]
function card(model) {
  const el = $('#card').content.firstElementChild.cloneNode(true)
  const link = el.querySelector('a')
  const button = el.querySelector('button')
  link.href = '#' + routeKey(model)
  describeCard(model, link)
  showSource(el.querySelector('.source-badge'), model)
  link.onclick = openCard
  const title = el.querySelector('.model-name')
  title.textContent = model.name
  if (warned(model)) title.prepend(costIcon(model))
  link.classList.toggle('state-match', !!resultState)
  el.querySelector('.category').textContent = model.category
  el.querySelector('.bytes').textContent = bytes(model.sizeBytes)
  const info = el.querySelector('.permission')
  info.textContent =
    stateLabel(model) || (model.parts ? model.parts.length + ' parts' : model.animated ? 'Animated' : '')
  info.classList.toggle('show', !!info.textContent)
  // A cheap default is still cheap. Attach any more expensive alternative's
  // warning to the state count, never to the default model's thumbnail.
  const alternate = moreExpensiveState(model)
  if (alternate) info.prepend(costIcon(alternate, alternate.stateName + ' · '))
  star(button, model)
  button.onclick = () => toggleStar(model)
  return el
}

// Keep the first links, focus and decoded images in place when the rest
// arrives. Yield between off-screen batches on startup. A new result or a
// visit to the inspector supersedes any outstanding batch.
const cardData = new WeakMap()
let painting = 0
function busy() {
  $('#results').setAttribute('aria-busy', String(!!(painting || $('#refresh').disabled)))
}
function stopPainting() {
  cancelAnimationFrame(painting)
  painting = 0
  busy()
}
function showCards(progressive = false) {
  stopPainting()
  const previous = new Map(cards)
  cards.clear()
  previews.clear()
  let index = 0
  function append() {
    const start = index
    const end = progressive && !document.hidden ? Math.min(results.length, start + 64) : results.length
    const next = document.createDocumentFragment()
    let keep = 0
    for (; index < end; index++) {
      const model = results[index]
      let el = previous.get(model.id)
      const old = cardData.get(el)
      const state = resultState || choices.animated
      if (old?.model !== model || old.state !== state) {
        el = card(model)
        cardData.set(el, { model, state })
      }
      // The category heading is already visible here. Keep the metadata
      // line short enough to leave room for the state count on small cards.
      el.querySelector('.category').textContent = scope === 'favorites' || scope === 'home'
        ? kindName(model) + ' · ' + model.category
        : category ? model.section : model.category
      if (model.family) {
        const count = families.get(model.family)
        familyButton(el, model, ready ? (count > 1 ? count : 0) : 1)
      }
      cards.set(model.id, el)
      previews.watch(el.querySelector('.thumb'), model)
      if (index === keep && list.children[index] === el) keep++
      else next.append(el)
    }
    if (!start && !keep) list.replaceChildren(next)
    else {
      if (!start) while (list.children.length > keep) list.lastElementChild.remove()
      list.append(next)
    }
    painting = index < results.length ? requestAnimationFrame(append) : 0
    if (!painting) busy()
  }
  append()
}

function render(resetScroll = true, progressive = false) {
  if (!ready) return startPage()
  if (!selected && resetScroll) drawer()
  showHome()
  const home = scope === 'home'
  const matches = records.filter((m) => !ranks || ranks.has(m.id))
  const queried = resultState
    ? matches.map((m) => stateViews.get(m.id + '/' + resultState)).filter(Boolean)
    : matches
  const active = Object.keys(rules).filter((key) => choices[key]).map((key) => [key, choices[key]])
  const applied = selections()
  const tagged = queried.filter(m => applied.every(({ facet, value }) => m[facet.field].includes(value)))
  const matching = tagged.map(m => matchingView(m, active)).filter(Boolean)
  const filtered = matching.filter(m => onShelf(m))
  showSections(filtered)
  const inCategory = (m) => (!category || belongsTo(m, category)) && (!section || m.section === section)
  results = filtered.filter(inCategory)
  const filterCount = updateChoices(tagged.filter(m => onShelf(m) && inCategory(m)), results, active)
  const featuredRank = (m) => (category ? m.categoryRank ?? m.featured : m.featured)
  // Uncommitted additions sort ahead of the latest batch in newest-first order.
  const updated = (m) => m.updatedAt ?? Number.MAX_SAFE_INTEGER
  const compare = {
    featured: (a, b) => (ranks ? ranks.get(a.id) - ranks.get(b.id) : featuredRank(a) - featuredRank(b)),
    newest: (a, b) => updated(b) - updated(a),
    oldest: (a, b) => updated(a) - updated(b),
    name: () => 0,
    category: (a, b) => collator.compare(a.category, b.category),
    most: (a, b) => b.triangles - a.triangles,
    fewest: (a, b) => a.triangles - b.triangles,
    largest: (a, b) => b.sizeBytes - a.sizeBytes,
    smallest: (a, b) => a.sizeBytes - b.sizeBytes,
  }[order.value]
  if (home) {
    const byId = new Map(records.map(m => [m.id, m]))
    results = highlights.map(id => byId.get(id)).filter(Boolean)
    if (!results.length) results = records.slice(0, highlights.length)
  } else results.sort((a, b) => compare(a, b) || collator.compare(a.name, b.name) || collator.compare(a.id, b.id))
  $('#heading').textContent = $('#heading').title = home ? 'Home' : category || shelves[scope]
  $('#assets').dataset.scope = scope
  $('#count').textContent = home ? '' : results.length
  $('#result-status').textContent = home ? '' :
    results.length +
    ' ' +
    shelves[scope].toLowerCase() +
    (category ? ' in ' + category : '') +
    (section ? ' · ' + section : '') +
    applied.map(({ facet, value }) => ' · ' + facet.key + ' ' + value).join('')
  if (!selected) pageInfo([category || shelves[scope], section, ...applied.map(item => item.value)].filter(Boolean).join(' · '))
  sorts.featured = ranks ? 'Relevance' : 'Featured'
  order.title = 'Sort by · ' + sorts[order.value]
  order.setAttribute('aria-description', sorts[order.value])
  sortPanel.update()
  for (const [name, control] of Object.entries(controls)) {
    pressed(control, name === scope)
    control.querySelector('.total').textContent = matching.filter((m) => onShelf(m, name)).length
  }
  for (const b of $$('[data-scope]')) pressed(b, b.dataset.scope === scope)
  for (const el of $$('#categories button')) {
    pressed(el, category === el.dataset.value)
    el.querySelector('.total').textContent = filtered.filter((m) => belongsTo(m, el.dataset.value)).length
  }
  const url = new URL(location.href)
  url.search = ''
  for (const [key, val] of Object.entries({
    scope: home || scope === 'models' ? '' : scope,
    category,
    section,
    q: search.value.trim(),
    sort: order.value === 'featured' ? '' : order.value,
  })) {
    if (val) url.searchParams.set(key, val)
  }
  for (const [key, value] of active) url.searchParams.set(key, value)
  for (const { facet, value } of applied) url.searchParams.append(facet.key, value)
  if (!home && !url.search) url.searchParams.set('scope', scope)
  if (location.href !== url.href) {
    if (!location.search && !selected) history.pushState(null, '', url)
    else history.replaceState(history.state, '', url)
  }
  libraryQuery = url.search
  if (resetScroll && !selected) $('#results').scrollTop = 0
  families.clear()
  if (!home && order.value === 'featured' && !section && !filterCount && !ranks && scope !== 'favorites') {
    // A search, filter or explicit sort requests individual results.
    results = results.filter((m) => {
      if (!m.family) return true
      const total = (families.get(m.family) || 0) + 1
      families.set(m.family, total)
      return total === 1
    })
  }
  if (selected) {
    trail = trailFor(selected)
    position()
    ingredients(selected)
    return
  }
  list.hidden = !results.length
  showCards(progressive)
  if (results.length) $('#empty').hidden = true
  else if (!records.length)
    state('box', 'The kit is empty', 'Add a model and refresh the library.', 'Refresh library', refresh)
  else if (scope === 'favorites' && !records.some((m) => favorites.has(m.id))) {
    state('star', 'No favorites yet', 'Star an asset to keep it here.', 'Browse models', () =>
      changeShelf('models')
    )
  } else {
    const other = Object.keys(shelves).find(
      (s) => s !== scope && s !== 'favorites' && queried.some((m) => onShelf(m, s))
    )
    if (!results.length && ranks && other && !category && !filterCount) {
      state(
        'search',
        'No matches in ' + shelves[scope],
        'Your search matches another section.',
        'See ' + shelves[other].toLowerCase(),
        () => changeShelf(other)
      )
    } else
      state(
        'search',
        'No matching results',
        'Try another search or remove a filter.',
        'Clear filters',
        clearFilters
      )
  }
}
function clearFilters() {
  busy()
  const focused = $('#empty').contains(document.activeElement)
  resetChoices()
  category = search.value = ''
  warn()
  ranks = resultState = resultCost = null
  render()
  if (focused) search.focus()
}
function changeShelf(s) {
  const focused = $('#empty').contains(document.activeElement)
  // Keep active filters across shelves. The sidebar clears unavailable categories.
  if (scope === 'favorites' || s === 'favorites') category = section = ''
  scope = s
  drawer()
  if (ready) sidebar()
  render()
  if (focused) focusResults()
}
for (const [name, b] of Object.entries(controls)) b.onclick = () => changeShelf(name)
for (const b of $$('[data-scope]')) b.onclick = () => changeShelf(b.dataset.scope)
const sortPanel = panel('sort', order, notice, () => ({
  sorts, value: order.value,
  select(value) {
    sortPanel.close()
    if (order.value === value) return
    order.value = value
    render()
  },
}))
order.onkeydown = event => {
  if (!sortPanel.open && (event.key === 'ArrowDown' || event.key === 'ArrowUp')) {
    event.preventDefault()
    order.click()
  }
}
function queryIndex(restore = false, progressive = false) {
  if (!ready) return startPage()
  const query = search.value.trim()
  if (query) {
    const { ids, state, cost } = findMatches(query)
    resultCost = cost
    resultState = state
    ranks = new Map(ids.map((id, i) => [id, i]))
  } else ranks = resultState = resultCost = null
  warn()
  render(!restore, progressive)
}
search.oninput = () => {
  if (scope === 'home' && search.value.trim()) scope = 'models'
  queryIndex()
}

// The first page gives the gallery a head start on loading the full catalog.
const list = $('#assets')
const status = $('#load-status span')
let pageRequest

function pendingSlots() {
  const count = compact.matches ? 10 : 35
  while (list.children.length < count) {
    const slot = document.createElement('li')
    slot.className = 'skeleton'
    slot.setAttribute('aria-hidden', 'true')
    list.append(slot)
  }
}

async function startPage() {
  if (ready || selected) return
  if (!$('#refresh').disabled) return refresh()
  pageRequest?.abort()
  const task = (pageRequest = new AbortController())
  const id = location.hash.slice(1).split('/')[0]
  const canStart = scope !== 'favorites' && order.value === 'featured' &&
    !category && !search.value.trim() && !selections().length && !Object.keys(choices).length
  $('#count').textContent = ''
  $('#heading').textContent = scope === 'home' ? 'Home' : category || shelves[scope]
  for (const [name, control] of Object.entries(controls)) pressed(control, name === scope)
  for (const b of $$('[data-scope]')) pressed(b, b.dataset.scope === scope)
  order.title = 'Sort by · ' + sorts[order.value]
  showHome()
  if (records.length) {
    $('#results').scrollTop = 0
    records = results = []
    firstRows.clear()
    stateViews.clear()
    showCards()
  }
  $('#empty').hidden = true
  list.hidden = false
  if (status.textContent) status.textContent = 'Loading…'
  pendingSlots()
  if (id || !canStart || scope !== 'models') return
  try {
    const { rows, total } = await jsonFile('./featured.json', task.signal)
    if (task.signal.aborted || selected || ready || !rows.length) return
    $('#count').textContent = total
    records = prepare(rows, true)
    results = records.filter((item, index) => !item.family ||
      records.findIndex(other => other.family === item.family) === index)
    showCards()
    pendingSlots()
  } catch {
    // The full request is authoritative and has its own retry path.
  }
}

async function refresh() {
  const button = $('#refresh')
  if (button.disabled) return
  button.disabled = true
  $('#results').setAttribute('aria-busy', 'true')
  const reloading = ready
  const controller = new AbortController()
  const timeout = setTimeout(() => controller.abort(), 30000)
  const hint = setTimeout(() => {
    if (reloading) button.classList.add('busy')
    else status.textContent = results.length ? 'Loading more…' : 'Loading…'
  }, 350)
  const slow = setTimeout(() => {
    status.textContent = reloading ? 'Refreshing…' : 'Still loading…'
  }, 10000)
  try {
    // Give the first few cards priority. A slow or missing first page must
    // never hold up the catalog, including on the first visit.
    if (!ready && !cards.size)
      await Promise.race([startPage(), new Promise(resolve => setTimeout(resolve, 80))])
    const data = await jsonFile('./catalog.json', controller.signal)
    pageRequest?.abort()
    records = prepare(data)
    findMatches = indexCatalog(records)
    ready = true
    sidebar()
    await queryIndex(true, !reloading && !location.hash)
    route()
    if (reloading) notice('Library refreshed')
  } catch (error) {
    if (ready) warn('Refresh failed. Showing the last loaded catalog.', refresh)
    else if (cards.size || selected) {
      for (const slot of $$('#assets .skeleton')) slot.remove()
      warn('Couldn’t load the rest of the library.', refresh)
    } else {
      list.hidden = true
      state(
        'drive',
        'Couldn’t open the catalog',
        'Check that the Model Kit server is running and try again.',
        'Try again',
        refresh
      )
    }
  } finally {
    pageRequest?.abort()
    clearTimeout(hint)
    clearTimeout(slow)
    clearTimeout(timeout)
    status.textContent = ''
    button.disabled = false
    button.classList.remove('busy')
    busy()
  }
}
$('#refresh').onclick = refresh

// Selection is a route. Arrow navigation replaces the route so a single
// Back always restores the user's filtered and sorted position in the grid.
const inspector = $('#inspect')
const message = $('#stage-message')
const placeholder = $('#transition')
const viewport = $('#viewport')

function clearView() {
  mounted?.abort()
  mounted = view = undefined
  $('#texture-maps').hidden = true
  $('#map-links').replaceChildren()
  viewport.replaceChildren()
  $('.scene-switch').hidden = true
  configurePlayback(null)
}

function route() {
  const key = location.hash.slice(1)
  const id = key.split('/')[0]
  const base = records.find((m) => m.id === id)
  const model = key === id ? base : stateViews.get(key)
  if (key && !model) {
    if (!ready) return
    history.replaceState(null, '', location.pathname + location.search)
    notice('That asset or state is no longer in the catalog.')
  }
  if (model === selected) return
  if (model?.levels !== selected?.levels) detail.close()
  if (model) {
    if (!selected) {
      filtersPanel.close()
      sortPanel.close()
      drawer()
      scrollBefore = $('#results').scrollTop
      stopPainting()
      previews.clear()
    }
    if (!selected || !trail.some((item) => item.id === id)) trail = trailFor(model)
    const switching = selected?.id === model.id
    selected = model
    $('#library').hidden = true
    inspector.hidden = false
    show(model, switching)
  } else if (selected) {
    const current = selected.id
    loading?.abort()
    clearView()
    selected = undefined
    expand(false)
    inspector.hidden = true
    $('#library').hidden = false
    pageInfo()
    if (returning) {
      const next = returning
      returning = null
      next()
    } else {
      if (ready) {
        sidebar()
        render(false)
      } else if (cards.has(current)) {
        list.hidden = false
        showCards()
        if ($('#refresh').disabled) pendingSlots()
      } else startPage()
      $('#results').scrollTop = scrollBefore
      const link = cards.get(current)?.querySelector('a') || $('#home:not([hidden]) a') || $('#assets a') || search
      link.focus({ preventScroll: true })
      link.scrollIntoView({ block: 'nearest' })
    }
  }
}
function back(action) {
  if (history.state?.fromDetail) {
    if (!action) {
      history.back()
      return
    }
    history.replaceState(null, '', location.pathname + location.search)
    route()
    action()
    return
  }
  returning = action
  if (history.state?.fromLibrary) history.back()
  else {
    history.replaceState(null, '', location.pathname + location.search)
    route()
  }
}
function move(index) {
  if (!trail[index] || !selected) return
  history.replaceState(history.state, '', '#' + routeKey(trail[index]))
  route()
}
addEventListener('popstate', () => {
  if (libraryQuery !== location.search) restoreLibrary()
  route()
})
addEventListener('hashchange', route)
$('#back').onclick = () => back()
$('#previous').onclick = () => move(trailIndex() - 1)
$('#next').onclick = () => move(trailIndex() + 1)
$('#save').onclick = () => toggleStar(selected)

function selectState(choice) {
  if (!choice || !selected || selected.state === choice.id) return
  history.replaceState(history.state, '', '#' + selected.id + '/' + choice.id)
  route()
}

function detailPicker(model) {
  lod.hidden = !model.levels || model.levels.length < 2
  if (lod.hidden) {
    delete lod.dataset.level
    label(lod, 'Level of detail')
    return
  }
  label(lod, 'Level of detail, ' + lodName(model.level, model.levels.length))
  lod.dataset.level = model.level
  detail.update()
}

function statePicker(model) {
  detailPicker(model)
  const variants = model.variants?.length > 1 ? model.variants : []
  $('#state-picker').hidden = !variants.length
  const options = $('#state-options')
  const restore = options.contains(document.activeElement)
  options.replaceChildren(
    ...variants.map((levels) => {
      const level = matchingLevel(model, levels)
      const choice = levels[level]
      const name = variantName(model, levels[0])
      const button = document.createElement('button')
      button.className = 'state-row'
      button.dataset.state = choice.id
      pressed(button, model.state === choice.id)
      const count = choice.triangles.toLocaleString()
      const size = bytes(choice.sizeBytes)
      for (const field of [name, count, size]) {
        const span = document.createElement('span')
        span.textContent = field
        button.append(span)
      }
      if (warned(choice)) button.firstElementChild.append(costIcon(choice))
      const detail = levels.length > 1 ? ', ' + lodName(level, levels.length) : ''
      button.title = name + detail + ' · ' + choice.description + (warned(choice) ? ' ' + costSummary(choice) : '')
      button.setAttribute(
        'aria-label',
        name + detail + ', ' + count + ' triangles, ' + size + (warned(choice) ? ', ' + costSummary(choice) : '')
      )
      button.onclick = () => selectState(choice)
      return button
    })
  )
  if (restore) options.querySelector('[aria-pressed="true"]')?.focus({ preventScroll: true })
}
function ingredients(model) {
  const recipe = model.kind !== 'model'
  const copies = new Map()
  for (const p of model.parts || []) {
    const key = p.id + (p.state ? '/' + p.state : '')
    copies.set(key, (copies.get(key) || 0) + 1)
  }
  for (const key of model.usedIn || []) copies.set(key, 1)
  $('#ingredients').hidden = !copies.size
  $('#ingredients h2 span').textContent = recipe ? 'Parts' : 'Used in'
  $('#parts-count').textContent = recipe ? model.parts.length : copies.size
  $('#parts').replaceChildren(
    ...[...copies].map(([id, n]) => {
      const part = stateViews.get(id) || records.find((r) => r.id === id)
      const a = document.createElement('a')
      a.href = '#' + id
      const name = document.createElement('span')
      name.textContent =
        (part?.name || id) + (part?.stateName ? ' · ' + part.stateName : '') + (n > 1 ? ' × ' + n : '')
      if (!recipe && part) {
        const kind = document.createElement('small')
        kind.textContent = kindName(part)
        a.append(kind)
      }
      a.append(name)
      if (part && sourceLabel(part)) {
        const badge = $('#card').content.querySelector('.source-badge').cloneNode(true)
        showSource(badge, part)
        a.append(badge)
      }
      if (warned(part)) a.append(costIcon(part))
      a.title = 'Inspect ' + (part?.name || id)
      a.onclick = (event) => {
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
        event.preventDefault()
        history.pushState({ fromDetail: model.id }, '', a.hash)
        route()
      }
      const row = document.createElement('li')
      row.append(a)
      return row
    })
  )
}

function position() {
  const index = trailIndex()
  $('#position').textContent = index + 1 + ' / ' + (ready ? trail.length : '…')
  $('#previous').disabled = index <= 0
  $('#next').disabled = index >= trail.length - 1
}

function details(model, switching) {
  $('#texture-maps').setAttribute('aria-busy', 'true')
  $('#texture-maps').inert = true
  if (model.category !== 'Materials') $('#texture-maps').hidden = true
  const parent = records.find((r) => r.id === history.state?.fromDetail)
  const destination = scope === 'home' ? 'Home' : 'Library'
  $('#back span').textContent = !parent ? destination : kindName(parent)
  label($('#back'), 'Back to ' + (parent?.name || destination.toLowerCase()) + ' (Esc)')
  const title = model.name + (model.state ? ' · ' + model.stateName : '')
  const description = model.description.startsWith(model.name + ' with a bottom-centre pivot.')
    ? 'Pivot at the centre of the base.'
    : model.description
  pageInfo(title, title + '. ' + description)
  position()
  $('#name').textContent = model.name
  const projection = model.preview?.position && model.preview?.target
  $('#camera-info').hidden = !projection
  if (projection) {
    const coordinates = xyz => xyz.map(n => Number(n.toFixed(3))).join(', ') + ' m'
    $('#camera-eye').textContent = coordinates(model.preview.position)
    $('#camera-target').textContent = coordinates(model.preview.target)
    $('#camera-fov').textContent = (model.preview.fov ?? 28) + '°'
  }
  label($('#fit'), projection ? 'Fit whole mesh (F)' : 'Fit to view (F)')
  label($('#reset'), projection ? 'Restore backdrop view (R)' : 'Reset camera (R)')
  const current = belongsTo(model, category) ? category : model.category
  $('#category span').textContent = [kindName(model), current, model.section].join(' · ')
  $('#category').onclick = () =>
    back(() => {
      scope = shelf(model)
      category = current
      section = model.section || ''
      resetChoices()
      search.value = ''
      if (ready) sidebar()
      queryIndex()
    })
  star($('#save'), model)
  showCost(model, switching)
  statePicker(model)
  $('#description').textContent = description
  const placement = $('#placement')
  placement.hidden = !model.notes && !model.placement
  placement.replaceChildren()
  if (model.placement) {
    const list = document.createElement('dl')
    list.className = 'stats'
    list.setAttribute('aria-label', 'Placement')
    for (const [name, value] of Object.entries(model.placement)) {
      const term = document.createElement('dt')
      term.textContent = name
      const detail = document.createElement('dd')
      detail.textContent = value
      list.append(term, detail)
    }
    placement.append(list)
  } else if (model.notes) {
    const text = document.createElement('p')
    text.textContent = model.notes
    placement.append(text)
  }
  const source = $('#source')
  source.textContent = model.summary || ''
  if (model.source && model.source !== model.createdFor) {
    const label = document.createElement(model.source.startsWith('builders/') ? 'code' : 'span')
    label.textContent = model.source
    source.append(label)
  }
  source.hidden = !source.textContent
  $('.origin h2').textContent = source.hidden ? 'Files' : 'Source'
  $('#credit').textContent = model.credit || model.source || ''
  $('#creator').hidden = !model.creatorModel
  $('#creator span').textContent = model.creatorModel || ''
  const external = $('#outside-credit')
  external.hidden = !model.createdFor
  external.textContent = model.createdFor ? 'Created for ' + model.createdFor : ''

  $('#references').replaceChildren(
    ...(model.references || []).map((url) => {
      const a = document.createElement('a')
      a.href = url
      a.target = '_blank'
      a.rel = 'noopener noreferrer'
      a.textContent = new URL(url).hostname + ' / ' + url.split('/').filter(Boolean).at(-1).replaceAll('_', ' ')
      return a
    })
  )
  if (model.collection) {
    const link = document.createElement('a')
    link.textContent = model.collection.name + ' collection ZIP'
    link.href = model.collection.url
    link.download = ''
    $('#references').prepend(link)
  }
  const license = $('#license')
  license.hidden = !model.license
  if (model.license === 'CC0-1.0') {
    license.href = './kit/LICENSE-CC0.txt'
    license.textContent = 'CC0 1.0 Universal · License text'
  } else {
    license.removeAttribute('href')
    license.textContent = model.license || ''
  }
  $('#policy').textContent = model.scale === 'Metres, Y up.' ? 'Y up' : model.scale
  $('#tags').replaceChildren(...facets.filter(f => model[f.field].length).map(facet => {
    const row = document.createElement('div')
    const heading = document.createElement('span')
    heading.textContent = facet.name
    row.append(heading)
    for (const value of model[facet.field]) {
      const button = document.createElement('button')
      button.textContent = value
      button.title = 'Browse ' + shelves[shelf(model)].toLowerCase() + ' by ' + facet.key
      button.onclick = () => back(() => {
        scope = shelf(model)
        resetChoices()
        facet.selected.add(value)
        category = section = search.value = ''
        if (ready) sidebar()
        queryIndex()
      })
      row.append(button)
    }
    return row
  }))
  const status = $('#status')
  status.querySelector('span').textContent = sourceLabel(model)
  status.hidden = !sourceLabel(model)
  status.classList.toggle('has-source', !!sourceLabel(model))
  const recipe = model.kind !== 'model'
  ingredients(model)
  const filename = downloadName(model)
  const primary = $('#kit')
  primary.href = model.packUrl
  primary.download = filename + '.zip'
  primary.lastChild.textContent = recipe ? 'Get parts ZIP' : 'Get ZIP'
  primary.title = recipe
    ? 'Save the recipe, parts, metadata and credits'
    : 'Save this GLB, metadata and credits'
  const download = $('#download')
  download.href = model.url
  download.download = filename + (recipe ? '.json' : '.glb')
  download.lastChild.textContent = recipe ? 'Get recipe' : 'Download GLB'
  download.title = recipe ? 'Save the editable recipe JSON' : 'Download this GLB · ' + bytes(model.sizeBytes)
  $('#still-file').href = model.thumbnail
  $('#still-file').download = filename + '.webp'
  $('#metadata').hidden = recipe
  $('#metadata').href = model.metadataUrl
  $('#metadata').download = filename + '.json'
  if (!view) catalogStats(model)
  if (!switching) $('#details').scrollTop = 0
  if (!switching && !inspector.classList.contains('expanded')) $('#name').focus({ preventScroll: true })
}

function showMaps(model, file, signal) {
  const panel = $('#texture-maps')
  panel.hidden = !file.maps?.length
  panel.setAttribute('aria-busy', 'false')
  panel.inert = false
  const links = $('#map-links')
  links.replaceChildren()
  if (panel.hidden) return
  panel.querySelector('h2 span').textContent = file.band ? 'Tiles horizontally' : 'Tiles on both axes'
  for (const map of file.maps) {
    const link = $('#map-link').content.firstElementChild.cloneNode(true)
    const url = URL.createObjectURL(map.blob)
    signal.addEventListener('abort', () => URL.revokeObjectURL(url), { once: true })
    link.href = url
    link.download = downloadName(model) + '-' + map.filename
    link.querySelector('img').src = url
    link.querySelector('span').textContent = map.name
    const format = map.blob.type.slice(6).toUpperCase()
    const info = [map.dimensions, format, map.channels].filter(Boolean).join(' · ')
    link.querySelector('small').textContent = info
    link.title = 'Download ' + map.name + ' · ' + info
    link.setAttribute('aria-label', link.title)
    links.append(link)
  }
}

function catalogStats(model) {
  $('#format').textContent = (model.parts ? 'GLB parts · ' : 'GLB 2.0 · ') + bytes(model.sizeBytes)
  for (const [i, field] of ['width', 'height', 'depth'].entries()) {
    $('#' + field).textContent = model.dimensionsMeters ? measure(model.dimensionsMeters[i]) : '—'
  }
  $('#triangles').textContent = model.triangles.toLocaleString()
  $('#meshes').textContent = $('#surfaces').textContent = '—'
}

// Keep the same comparison when stepping through the material library.
let surface = { shape: 'sphere', repeats: 1 }
function resetTools(pose, swatch) {
  pressed($('#ground'), pose?.grid ?? false)
  pressed($('#spin'), pose?.spin ?? false)
  for (const el of $$('[data-mode]')) {
    el.hidden = swatch
    pressed(el, el.dataset.mode === (pose?.mode || 'material'))
  }
  for (const el of $$('[data-shape]')) {
    el.hidden = !swatch
    pressed(el, el.dataset.shape === surface.shape)
  }
  $('#repeat-control').hidden = !swatch
  $('#repeat').value = surface.repeats
  $('#materials').setAttribute('aria-label', swatch ? 'Material preview' : 'Surface display')
}

const clip = $('#clip'),
  play = $('#play'),
  scrub = $('#scrub')
function updatePlayback(player) {
  const { time, duration, playing, atRest } = player
  const action = playing ? 'Pause animation' : 'Play animation'
  if (play.getAttribute('aria-label') !== action) {
    label(play, action, playing ? 'pause' : 'play')
    play.title = action + ' (Space)'
  }
  if ($('#stop').disabled !== atRest) $('#stop').disabled = atRest
  scrub.value = time
  const stamp = time.toFixed(1) + ' / ' + duration.toFixed(1) + ' s'
  if ($('#clip-time').textContent !== stamp) {
    $('#clip-time').textContent = stamp
    scrub.setAttribute('aria-valuetext', time.toFixed(1) + ' of ' + duration.toFixed(1) + ' seconds')
  }
}
function configurePlayback(player) {
  $('#transport').hidden = !player
  $('#dimension-title').textContent = player ? 'Rest dimensions' :
    selected?.category === 'Materials' ? 'Swatch dimensions' :
    selected?.category === 'Backdrops' ? 'Mesh bounds' : 'Dimensions'
  $('#space-action').textContent = player ? 'Play or pause animation' : 'Turntable'
  $('#spin').title = player ? 'Turntable' : 'Turntable (Space)'
  clip.replaceChildren()
  if (!player) return
  const name = $('#clip-name')
  name.hidden = player.names.length > 1
  clip.hidden = !name.hidden
  name.textContent = name.title = player.names[0]
  if (!clip.hidden) {
    clip.replaceChildren(...player.names.map((text, i) => new Option(text, i)))
    clip.selectedIndex = player.index
  }
  player.onChange = updatePlayback
  scrub.max = player.duration
  updatePlayback(player)
}
clip.onchange = () => {
  const player = view?.player
  if (!player) return
  player.stop(clip.selectedIndex)
  scrub.max = player.duration
}
play.onclick = () => {
  const player = view?.player
  if (player?.playing) player.pause()
  else player?.play()
}
$('#stop').onclick = () => view?.player?.stop()
$('#replay').onclick = () => view?.player?.play(true)
scrub.onpointerdown = () => view?.player?.pause()
scrub.oninput = () => view?.player?.seek(scrub.valueAsNumber)

function updateStats() {
  const { size, triangles, meshes, materials, bytes: length } = view.stats
  $('#format').textContent = (selected.parts ? 'GLB parts · ' : 'GLB 2.0 · ') + bytes(length)
  $('#width').textContent = measure(size.x)
  $('#height').textContent = measure(size.y)
  $('#depth').textContent = measure(size.z)
  $('#triangles').textContent = triangles.toLocaleString()
  $('#meshes').textContent = meshes.toLocaleString()
  $('#surfaces').textContent = materials.toLocaleString()
  label($('#ground'), 'Ground grid, ' + view.step + ' spacing (G)')
  configurePlayback(view.player)
}
const scene = $('#scene')
scene.onchange = () => {
  if (!view) return
  try {
    view.select(scene.selectedIndex)
    updateStats()
  } catch {
    notice('This scene could not be shown.')
  }
  scene.selectedIndex = view.index
  scene.title = view.scenes[view.index]
}

async function show(model, switching = false) {
  // Cancel only the pending file. The mounted view stays interactive until
  // its replacement is ready, even if several selections are skipped.
  loading?.abort()
  const attempt = new AbortController()
  loading = attempt
  const { signal } = attempt
  details(model, switching)
  viewport.setAttribute('aria-busy', 'true')
  message.classList.remove('failed', 'waiting')
  message.hidden = false
  message.querySelector('span').hidden = false
  message.querySelector('p').textContent = 'Loading model…'
  message.querySelector('button').hidden = true
  let still = model.thumbnail
  function showStill() {
    placeholder.onerror = () => {
      still = null
      placeholder.hidden = true
      $('#stage').classList.remove('has-preview')
      if (message.classList.contains('failed')) message.querySelector('p').textContent = 'Preview unavailable.'
    }
    placeholder.hidden = !still
    $('#stage').classList.toggle('has-preview', !!still)
    if (still) placeholder.src = still
    else placeholder.removeAttribute('src')
  }
  if (!view) showStill()
  const hint = setTimeout(() => message.classList.add('waiting'), 400)
  const timeout = setTimeout(() => {
    attempt.abort()
    failed('The model took too long to open.')
  }, 30000)
  const clear = () => {
    clearTimeout(timeout)
    clearTimeout(hint)
  }
  signal.addEventListener('abort', clear, { once: true })
  function failed(reason) {
    clearView()
    catalogStats(model)
    showStill()
    viewport.setAttribute('aria-busy', 'false')
    message.hidden = false
    message.classList.add('failed')
    message.querySelector('span').hidden = true
    message.querySelector('p').textContent = still
      ? 'Showing a still. Interactive 3D unavailable.'
      : 'Preview unavailable. ' + reason
    message.querySelector('button').hidden = false
    message.querySelector('button').onclick = () => show(model, true)
  }
  try {
    const file = await readModel(model, signal)
    if (signal.aborted) {
      file.dispose()
      return
    }
    // Take the camera at handoff, including any moves made during the fetch.
    const pose = view?.id === model.id ? view.pose() : undefined
    mounted?.abort()
    mounted = attempt
    resetTools(pose, !!file.sample)
    view = inspect(model, file, viewport, $('#scale'), signal, pose, surface)
    updateStats()
    showMaps(model, file, signal)
    scene.replaceChildren(...view.scenes.map((name, i) => new Option(name, i)))
    scene.selectedIndex = view.index
    scene.title = view.scenes[view.index]
    $('.scene-switch').hidden = view.scenes.length < 2
    view.resize()
    placeholder.hidden = true
    placeholder.onerror = null
    placeholder.removeAttribute('src')
    $('#stage').classList.remove('has-preview')
    message.hidden = true
  } catch (error) {
    if (signal.aborted) return
    failed(error.message)
  } finally {
    clear()
    if (loading === attempt) {
      loading = undefined
      viewport.setAttribute('aria-busy', 'false')
    }
  }
}

function expand(on) {
  inspector.classList.toggle('expanded', on)
  pressed($('#expand'), on)
  $('#expand').setAttribute('aria-expanded', String(on))
  if (on && $('#details').contains(document.activeElement)) $('#expand').focus({ preventScroll: true })
  label($('#expand'), on ? 'Show details (E)' : 'Expand viewer (E)', on ? 'shrink' : 'expand')
}
$('#expand').onclick = () => expand(!inspector.classList.contains('expanded'))
$('#fit').onclick = () => view?.fit(false)
$('#reset').onclick = () => {
  pressed($('#spin'), false)
  view?.spin(false)
  view?.fit(true)
}
$('#plus').onclick = () => view?.zoom(1.23)
$('#minus').onclick = () => view?.zoom(1 / 1.23)
for (const [id, action] of [
  ['spin', 'spin'],
  ['ground', 'grid'],
]) {
  const button = $('#' + id)
  button.onclick = () => {
    const on = button.getAttribute('aria-pressed') !== 'true'
    pressed(button, on)
    view?.[action](on)
  }
}
for (const el of $$('[data-mode]'))
  el.onclick = () => {
    for (const button of $$('[data-mode]')) pressed(button, button === el)
    view?.mode(el.dataset.mode)
  }
function previewSurface(shape) {
  const repeats = Number($('#repeat').value)
  if (!view || (surface.shape === shape && surface.repeats === repeats)) return
  view.sample(shape, repeats)
  surface = { shape, repeats }
  for (const button of $$('[data-shape]')) pressed(button, button.dataset.shape === shape)
  label($('#ground'), 'Ground grid, ' + view.step + ' spacing (G)')
}
for (const button of $$('[data-shape]')) button.onclick = () => previewSurface(button.dataset.shape)
$('#repeat').onchange = () => previewSurface(surface.shape)

addEventListener('keydown', (event) => {
  if (event.metaKey || event.ctrlKey || event.defaultPrevented || help.open || event.isComposing) return
  const key = event.key
  // Let the open panel own Escape and its keyboard navigation.
  if (filtersPanel.open || sortPanel.open || detail.open) return
  if (event.target === search) {
    if (key === 'Escape' && !search.value) search.blur()
    if (key === 'Enter') {
      event.preventDefault()
      focusResults()
    }
    return
  }
  if (filterDialog.open) {
    if (key === 'Escape') {
      event.preventDefault()
      drawer()
    }
    return
  }
  if (event.target === order || event.target === scene || event.target === clip || event.target === $('#repeat')) return
  if (event.target === scrub && key !== ' ' && key !== 'Escape') return
  if (key === '?') {
    event.preventDefault()
    showHelp()
  } else if (key === '/') {
    event.preventDefault()
    if (selected)
      back(() => {
        render(false)
        search.select()
        search.focus()
      })
    else {
      search.focus()
      search.select()
    }
  } else if (key === 'Escape') {
    if (inspector.classList.contains('expanded')) expand(false)
    else if (selected) back()
  } else if (selected) {
    if (event.altKey && key.startsWith('Arrow')) {
      event.preventDefault()
      view?.orbit(
        Number(key === 'ArrowRight') - Number(key === 'ArrowLeft'),
        Number(key === 'ArrowDown') - Number(key === 'ArrowUp')
      )
    } else if (key === 'Home' || key === 'End' || key === 'ArrowLeft' || key === 'ArrowRight') {
      event.preventDefault()
      move(key === 'Home' ? 0 : key === 'End' ? trail.length - 1 : trailIndex() + (key === 'ArrowLeft' ? -1 : 1))
    } else if (view && !(key === ' ' && event.target.closest('button, a, summary'))) {
      const id = {
        ' ': view.player ? 'play' : 'spin',
        g: 'ground',
        e: 'expand',
        f: 'fit',
        r: 'reset',
        '+': 'plus',
        '=': 'plus',
        '-': 'minus',
      }[key.toLowerCase()]
      if (id) {
        event.preventDefault()
        $('#' + id).click()
      }
    }
  }
})
refresh()
