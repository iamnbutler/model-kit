// Only these non-modal panels need React. The surrounding viewer owns
// the selected files, counts and routes. No engine or catalog state lives here.
import { useLayoutEffect, useMemo, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { Composite, CompositeItem, Dialog, useCompositeStore } from '@ariakit/react'
import { CompositeRenderer } from '@ariakit/react-components/composite/composite-renderer'

const origins = [
  ['', 'All', 'All origins'],
  ['original', 'Original', 'No outside inputs'],
  ['sourced', 'Sourced', 'Includes outside models, textures or other inputs'],
]
const flags = [
  ['animated', 'Animated', 'Animation in the selected GLB'],
  ['stateful', 'Multiple states', 'Two or more saved states, including poses, finishes or levels of detail'],
]

function Terms({ group, search, collator }) {
  const { options: tagCounts, selected: tags, name } = group
  const plural = name.toLowerCase()
  const [query, setQuery] = useState('')
  const list = useRef(null)
  // Observe a single CSS row, even when the list is short or empty. The
  // renderer measures visible labels separately for wrapped text.
  const ruler = useRef(null)
  const [rowSize, setRowSize] = useState(null)
  useLayoutEffect(() => {
    const node = ruler.current
    const measure = () => setRowSize(node.getBoundingClientRect().height)
    measure()
    const observer = new ResizeObserver(measure)
    observer.observe(node)
    return () => observer.disconnect()
  }, [])
  const atEnd = useRef(false)
  const track = useRef(null)
  useLayoutEffect(() => {
    if (!rowSize) return
    const scroller = list.current
    const observer = new ResizeObserver(() => {
      // Measuring longer rows can grow the track after a jump to the end.
      if (atEnd.current) scroller.scrollTop = scroller.scrollHeight
    })
    observer.observe(track.current)
    return () => observer.disconnect()
  }, [rowSize])
  const term = query.trim().toLowerCase().replace(/\s+/g, '-')
  const items = useMemo(() => {
    const rows = []
    for (const [tag, count] of tagCounts) {
      if (!tag.includes(term)) continue
      const rank = !term ? Number(tags.has(tag)) : tag === term ? 2 : Number(tag.startsWith(term))
      rows.push({ id: 'tag-option-' + tag, tag, count, rank })
    }
    return rows.sort((a, b) => b.rank - a.rank || b.count - a.count || collator.compare(a.tag, b.tag))
  }, [tagCounts, term, tags, collator])
  const store = useCompositeStore({ orientation: 'vertical' })
  useLayoutEffect(() => {
    const focused = list.current.contains(document.activeElement) && document.activeElement.id
    store.setActiveId(focused || (items.length ? items[0].id + '/box' : undefined))
    atEnd.current = false
    list.current.scrollTop = 0
    if (focused) document.activeElement.scrollIntoView({ block: 'nearest' })
  }, [items, store])
  function toggle(tag) {
    setQuery('')
    group.toggle(tag)
  }
  function keyDown(event) {
    if (event.nativeEvent.isComposing || event.altKey || event.ctrlKey || event.metaKey || !items.length) return
    const first = items[0]
    if (event.key === 'Enter') {
      event.preventDefault()
      if (term) toggle(first.tag)
    } else if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
      event.preventDefault()
      store.move((event.key === 'ArrowDown' ? first : items.at(-1)).id + '/box')
    }
  }
  const n = tagCounts.size
  return <>
    <div className="tag-heading">
      <label htmlFor="tag-search">{name}</label>
      <span id="tag-hint">Match all selected</span>
    </div>
    <label className="search">
      <svg viewBox="0 0 24 24" aria-hidden="true"><use href="#i-search"/></svg>
      <input id="tag-search" ref={search} type="search" autoComplete="off" spellCheck={false}
        placeholder={'Search ' + (n ? n.toLocaleString() + ' ' : '') + (n === 1 ? plural.slice(0, -1) : plural)}
        aria-label={'Search ' + plural} aria-controls="tag-options" aria-describedby="tag-hint"
        value={query} onChange={e => setQuery(e.target.value)} onKeyDown={keyDown}/>
    </label>
    <span ref={ruler} aria-hidden="true" className="tag-ruler"/>
    <Composite store={store} id="tag-options" ref={list} role="group" aria-label={name}
        aria-describedby="tag-hint" hidden={!items.length}
        onScroll={({ currentTarget: el }) => {
          atEnd.current = el.scrollTop > 0 && el.scrollTop + el.clientHeight >= el.scrollHeight - 1
        }}>
      {rowSize && <CompositeRenderer ref={track} items={items} overscan={5} initialItems={10} estimatedItemSize={rowSize}>
        {({ id, ref, style, tag, count, index, rank, ...position }) =>
          <label key={id} ref={ref} style={style} id={id}>
            <CompositeItem {...position} id={id + '/box'} tabIndex={0} render={<input type="checkbox"/>}
              value={tag} checked={tags.has(tag)} onChange={() => toggle(tag)}
              onKeyDown={e => {
                if (e.key === 'ArrowUp' && !index) {
                  e.preventDefault()
                  search.current.focus()
                }
              }}/>
            {tag}<span className="total">{count}</span>
          </label>}
      </CompositeRenderer>}
    </Composite>
    <p id="tag-empty" role="status" hidden={!!items.length}>
      {term ? 'No matching ' + plural : 'No ' + plural + ' for these results'}
    </p>
  </>
}

function Facets({ data }) {
  const { choices, counts, change, hasStates, limits, bytes } = data
  return <form id="facets" autoComplete="off" onSubmit={e => e.preventDefault()}>
    <div id="origin-label">Origin</div>
    <div className="segmented" role="group" aria-labelledby="origin-label">
      {origins.map(([value, name, title]) => <label key={value} title={title}>
        <input type="radio" tabIndex={0} name="origin" value={value} checked={(choices.origin || '') === value}
          onChange={() => change('origin', value)}/>
        {name} <span className="total">{counts.origin[value]}</span>
      </label>)}
    </div>
    <div className="filter-pair">
      {flags.map(([key, name, title]) => <label key={key} title={title} hidden={key === 'stateful' && !hasStates}>
        <input type="checkbox" tabIndex={0} name={key} value="1" checked={!!choices[key]}
          disabled={key === 'stateful' && !hasStates} onChange={e => change(key, e.target.checked ? '1' : '')}/>
        {name} <span className="total">{counts[key][1]}</span>
      </label>)}
    </div>
    <div className="filter-pair">
      {Object.entries(limits).map(([key, values]) => {
        const size = key === 'max_bytes'
        const name = size ? 'Max GLB size' : 'Max triangles'
        return <label className="limit" key={key}>{name}
          <select name={key} aria-label={name} value={choices[key] || ''} onChange={e => change(key, e.target.value)}>
            <option value="">Any</option>
            {values.map(n => <option key={n} value={n}>{size ? bytes(n) : n.toLocaleString()} ({counts[key][n]})</option>)}
          </select>
          <svg viewBox="0 0 24 24" aria-hidden="true"><use href="#i-down"/></svg>
        </label>
      })}
    </div>
  </form>
}

function Filters({ data, initial, close }) {
  const done = useRef(null)
  const [reset, setReset] = useState(0)
  const [index, setIndex] = useState(() => Math.max(0, data.groups.findIndex(g => g.selected.size)))
  return <>
    <div className="filter-body">
      <div className="segmented term-groups" role="group" aria-label="Filter by">
        {data.groups.map(({ name, selected }, i) =>
          <button type="button" key={name} aria-pressed={index === i} onClick={() => setIndex(i)}>
            {name}{selected.size ? ' · ' + selected.size : ''}
          </button>)}
      </div>
      <Terms group={data.groups[index]} search={initial} collator={data.collator} key={reset + '-' + index}/>
      <Facets data={data}/>
    </div>
    <footer>
      <button id="clear" tabIndex={0} className="text-button" title="Clear filters, category and search"
        disabled={!data.canClear} onClick={() => {
          done.current.focus({ preventScroll: true })
          setReset(n => n + 1)
          data.clear()
        }}>Clear all</button>
      <span id="filter-total">{data.total} {data.total === 1 ? 'result' : 'results'}</span>
      <button id="filter-done" ref={done} tabIndex={0} className="action primary" onClick={close}>Done</button>
    </footer>
  </>
}

function Sort({ data, initial }) {
  const { value, sorts, select } = data
  const store = useCompositeStore({ orientation: 'vertical', defaultActiveId: 'sort-' + value, focusLoop: true })
  return <>
    <div id="sort-label">Sort by</div>
    <Composite store={store} role="menu" aria-labelledby="sort-label">
      {Object.entries(sorts).map(([key, name]) =>
        <CompositeItem key={key} id={'sort-' + key} ref={key === value ? initial : null}
          role="menuitemradio" aria-checked={key === value} tabIndex={0}
          render={<button type="button" value={key}/>} onClick={() => select(key)}>
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12 4 4 10-10"/></svg>
          {name}
        </CompositeItem>)}
    </Composite>
  </>
}

function Detail({ data, initial }) {
  const { level, levels, select } = data
  return <>
    <label id="lod-label" htmlFor="lod-slider">Level of detail</label>
    <input id="lod-slider" ref={initial} type="range" min="0" max={levels.length - 1} step="1" tabIndex={0}
      value={level} aria-valuetext={levels[level].name} onChange={e => select(e.target.valueAsNumber)}/>
    <div className="lod-options">
      {levels.map(({ name, title, size }, i) => {
        const [number, grade] = name.split(' · ')
        return <button key={i} data-level={i} title={title} tabIndex={0} aria-pressed={i === level}
          aria-label={name + ', ' + size.replace('\n', ', ')}
          onClick={() => { select(i); initial.current.focus({ preventScroll: true }) }}>
          <span>{number}</span>{grade && <><span className="lod-dot"> · </span>{grade}</>}
          <small>{size}</small>
        </button>
      })}
    </div>
  </>
}

function Panel({ id, data, button, close }) {
  const panel = useRef(null)
  const initial = useRef(null)
  const filters = id === 'filter'
  const Component = { filter: Filters, sort: Sort, lod: Detail }[id]
  const title = { filter: 'Filters', sort: 'Sort by', lod: 'Level of detail' }[id]
  // Focusing the panel on touch avoids opening the software keyboard.
  const coarse = filters && matchMedia('(pointer: coarse)').matches
  return <Dialog unmountOnHide ref={panel} id={id + '-panel'} modal={false} portal={false}
    aria-label={title}
    style={id === 'lod' && data ? { '--stops': data.levels.length } : undefined}
    open={!!data} onClose={close} initialFocus={coarse ? panel : initial} finalFocus={button}
    getPersistentElements={() => [button]}>
    {data && <Component data={data} initial={initial} close={close}/>}
  </Dialog>
}

export function mount(id, button, close) {
  const root = createRoot(document.getElementById(id + '-root'))
  const show = data => root.render(<Panel {...{ id, button, close, data }}/>)
  return { show, hide: () => show(null) }
}
