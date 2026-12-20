import { useEffect } from 'react'

let activePopup: (() => void) | null = null

export function openPopup(dismiss: () => void): void {
  if (activePopup) activePopup()
  activePopup = dismiss
}

export function clearActivePopup(dismiss: () => void): void {
  if (activePopup === dismiss) activePopup = null
}

export function closeAnyOpenPopup(): void {
  if (activePopup) {
    const d = activePopup
    activePopup = null
    d()
  }
}

export function usePopupOutsideClick(): void {
  useEffect(() => {
    const onClick = (e: MouseEvent) => {
      if (!activePopup) return
      if (e.target instanceof Element && e.target.closest('.cdd, .cdp, .cdd-menu, .cdp-panel')) return
      closeAnyOpenPopup()
    }
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== 'Escape' || !activePopup) return
      e.stopPropagation()
      closeAnyOpenPopup()
    }
    document.addEventListener('click', onClick, true)
    document.addEventListener('keydown', onKey, true)
    return () => {
      document.removeEventListener('click', onClick, true)
      document.removeEventListener('keydown', onKey, true)
    }
  }, [])
}

const MARGEN_VIEWPORT = 8
const SEPARACION_DISPARADOR = 6

export function repositionPopup(
  trigger: HTMLElement,
  popup: HTMLElement,
  opts: { matchWidth?: boolean } = {},
): void {
  const r = trigger.getBoundingClientRect()
  const h = popup.offsetHeight
  const w = popup.offsetWidth
  const spaceBelow = window.innerHeight - r.bottom
  const spaceAbove = r.top
  let top = spaceBelow >= h + MARGEN_VIEWPORT || spaceBelow >= spaceAbove ? r.bottom + SEPARACION_DISPARADOR : r.top - h - SEPARACION_DISPARADOR
  top = Math.max(MARGEN_VIEWPORT, Math.min(top, window.innerHeight - h - MARGEN_VIEWPORT))
  const left = Math.max(MARGEN_VIEWPORT, Math.min(r.left, window.innerWidth - w - MARGEN_VIEWPORT))
  popup.style.top = `${top}px`
  popup.style.left = `${left}px`
  if (opts.matchWidth) popup.style.width = `${r.width}px`
}
