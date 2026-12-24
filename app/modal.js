// Native top-layer dialogs work in full screen and without loading the
// optional controls bundle. Explicit return targets also cover pointer opens
// in WebKit, where clicking a button need not give it focus.
export function modal(dialog, triggers) {
  let returnTo
  for (const trigger of triggers) {
    trigger.setAttribute('aria-haspopup', 'dialog')
    trigger.setAttribute('aria-controls', dialog.id)
  }
  dialog.addEventListener('keydown', (event) => {
    if (event.key !== 'Tab') return
    const targets = [...dialog.querySelectorAll('button:enabled, a[href]')].filter(el => el.getClientRects().length)
    const first = targets[0], last = targets.at(-1)
    if (first && (event.target === (event.shiftKey ? first : last) || event.target === dialog)) {
      event.preventDefault()
      ;(event.shiftKey ? last : first).focus()
    }
  })
  dialog.addEventListener('click', (event) => {
    if (event.target !== dialog) return
    const rect = dialog.getBoundingClientRect()
    if (event.clientX < rect.left || event.clientX > rect.right ||
        event.clientY < rect.top || event.clientY > rect.bottom) dialog.close()
  })
  dialog.addEventListener('close', () => {
    if (dialog.open || document.querySelector('dialog[open]')) return
    if (returnTo?.isConnected && returnTo.getClientRects().length)
      returnTo.focus({ preventScroll: true })
  })
  return (trigger = document.activeElement) => {
    if (dialog.open) return
    returnTo = trigger
    for (const target of dialog.querySelectorAll('button, a[href]')) target.tabIndex = 0
    dialog.showModal()
  }
}
