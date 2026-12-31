// Browser-only, across all shelves. The viewer still owns category, tag,
// family grouping, favorites and sorting. The selected file determines cost.
const tokens = (s) => s.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').match(/[\p{L}\p{N}]+/gu) || []
const inputs = new Map([
  ['model', 'model'], ['models', 'model'], ['mesh', 'model'], ['geometry', 'model'],
  ['textures', 'textures'], ['texture', 'textures'], ['material', 'materials'],
  ['materials', 'materials'], ['animation', 'animation'], ['other', 'other'],
])

export function categories(row) {
  return [row.category, ...(row.alsoIn || [])]
}

export function indexCatalog(rows) {
  const entries = rows.map((row) => {
    const fields = [
      row.name, row.id, row.tags.join(' '), [...categories(row), row.section].join(' '),
      [...row.materials, ...row.styles].join(' '), row.aliases.join(' '),
    ].map(tokens)
    const subjects = fields.length
    const components = row.states?.flatMap(state => state.subjects || []) || row.subjects || []
    fields.push(tokens(components.join(' ')), tokens(row.description), tokens(row.createdFor || ''),
      ...(row.states || []).map(s => tokens(s.name + ' ' + s.description)), tokens(row.source || ''), tokens(row.credit || ''))
    const alternatives = new Map()
    for (const state of row.states || []) {
      if (!state.subjects) continue
      const selected = fields.slice()
      selected[subjects] = tokens(state.subjects.join(' '))
      alternatives.set(state.id, selected)
    }
    return { row, fields, alternatives }
  })
  return function search(query) {
    const results = []
    let state = null, cost = null, stateful = false, family = null
    const terms = []
    for (const word of query.toLowerCase().split(/\s+/)) {
      if (word.startsWith('state:')) {
        const id = word.slice(6)
        if (!id || (state && state !== id)) return { state: null, ids: [] }
        state = id
      } else if (word.startsWith('family:')) family = word.slice(7)
      else if (word === 'has:states' || word === 'stateful') stateful = true
      else if (word.startsWith('cost:')) cost = word.slice(5)
      else terms.push(word)
    }
    let origin
    if (['sourced', 'original', 'originals'].includes(terms[0])) origin = terms.shift()
    const kinds = []
    while (origin === 'sourced' && inputs.has(terms[0])) kinds.push(inputs.get(terms.shift()))
    const phrase = terms.join(' '), words = tokens(phrase)
    for (const { row, fields, alternatives } of entries) {
      if (origin && (origin === 'sourced') !== (row.origin !== 'original')) continue
      if (!kinds.every((kind) => row.sourcedInputs?.includes(kind))) continue
      if (family !== null && row.family !== family) continue
      if (stateful && !row.states) continue
      const view = state ? row.states?.find((s) => s.id === state) : row
      if (!view) continue
      // Prefer an exact ID, then an exact name, then prefix hits in field order.
      const groups = alternatives.get(state) || fields
      const hits = words.map(word => groups.findIndex(list => list.some(t => t.startsWith(word))))
      if (hits.includes(-1)) continue
      const score = row.id === phrase ? -2 : row.name.toLowerCase() === phrase ? -1 :
        hits.reduce((n, i) => n + i, 0)
      results.push({ id: row.id, score, featured: row.featured, name: row.name })
    }
    results.sort((a, b) => a.score - b.score || a.featured - b.featured || a.name.localeCompare(b.name, 'en'))
    return { state, cost, ids: results.map((r) => r.id) }
  }
}
