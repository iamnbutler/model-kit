// The native toolbar, URL, and gallery all work before a panel is requested.
// The same production chunk serves the filters, sort and detail picker.
// Pointer, focus and click can arrive before the first request resolves.
// Share its promise across activations and all roots, even with no-store.
let controls, activePanel
const load = () => controls ??= import('./controls.js')

export function panel(id, button, notice, read) {
  let view, open = false
  const prepare = () => load().catch(() => {}) // report errors only on activation
  button.addEventListener('pointerdown', prepare)
  button.addEventListener('focus', prepare)
  function close() {
    if (!open) return
    open = false
    if (activePanel === close) activePanel = null
    button.setAttribute('aria-expanded', 'false')
    button.removeAttribute('aria-busy')
    view?.hide()
  }
  function update() {
    if (open && view) view.show(read())
  }
  button.onclick = async () => {
    if (open) return close()
    activePanel?.()
    activePanel = close
    open = true
    button.setAttribute('aria-expanded', 'true')
    if (!view) {
      button.setAttribute('aria-busy', 'true')
      const pending = new AbortController()
      const cancel = event => {
        if (event.key === 'Escape') {
          event.preventDefault()
          close()
        } else if (event.type !== 'keydown' && !button.contains(event.target)) close()
      }
      for (const type of ['keydown', 'pointerdown', 'focusin'])
        addEventListener(type, cancel, { signal: pending.signal })
      try {
        const { mount } = await load()
        if (!open) return
        view ??= mount(id, button, close)
      } catch {
        close()
        notice('Could not load the controls. Refresh the page and try again.')
        return
      } finally {
        pending.abort()
        button.removeAttribute('aria-busy')
      }
    }
    update()
  }
  return { close, update, get open() { return open } }
}
