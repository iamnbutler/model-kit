// Browser-only, across both shelves. The viewer still owns category, tag,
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
      row.name, row.id, row.tags.join(' '), [...categories(row), row.section].join(' '), row.aliases.join(' '),
      row.description, ...(row.states || []).map((s) => s.name + ' ' + s.description),
      row.source || '', row.credit || '',
    ]
    return { row, fields: fields.map(tokens) }
  })
  return function search(query) {
    const results = []
    let state = null, cost = null, stateful = false
    const terms = []
    for (const word of query.toLowerCase().split(/\s+/)) {
      if (word.startsWith('state:')) {
        const id = word.slice(6)
        if (!id || (state && state !== id)) return { state: null, ids: [] }
        state = id
      } else if (word === 'has:states' || word === 'stateful') stateful = true
      else if (word.startsWith('cost:')) cost = word.slice(5)
      else terms.push(word)
    }
    let origin
    if (['sourced', 'original', 'originals'].includes(terms[0])) origin = terms.shift()
    const kinds = []
    while (origin === 'sourced' && inputs.has(terms[0])) kinds.push(inputs.get(terms.shift()))
    const phrase = terms.join(' '), words = tokens(phrase)
    for (const { row, fields } of entries) {
      if (origin && (origin === 'sourced') !== (row.origin !== 'original')) continue
      if (!kinds.every((kind) => row.sourcedInputs?.includes(kind))) continue
      if (stateful && !row.states) continue
      const view = state ? row.states?.find((s) => s.id === state) : row
      if (!view) continue
      // Prefer an exact ID, then an exact name, then prefix hits in field order.
      const hits = words.map((word) => fields.findIndex((list) => list.some((t) => t.startsWith(word))))
      if (hits.includes(-1)) continue
      const score = row.id === phrase ? -2 : row.name.toLowerCase() === phrase ? -1 :
        hits.reduce((n, i) => n + i, 0)
      results.push({ id: row.id, score, featured: row.featured, name: row.name })
    }
    results.sort((a, b) => a.score - b.score || a.featured - b.featured || a.name.localeCompare(b.name, 'en'))
    return { state, cost, ids: results.map((r) => r.id) }
  }
}
