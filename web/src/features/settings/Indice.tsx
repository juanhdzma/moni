import { TEXTOS } from '@/lib/textos'
import { useEffect, useRef, useState } from 'react'

export const MARGEN_SECCION = 128
const MARGEN_SCROLL = MARGEN_SECCION + 12

export function Indice({ secciones, activa }: { secciones: readonly { id: string; titulo: string }[]; activa: boolean }) {
  const [actual, setActual] = useState(secciones[0]?.id)
  const nav = useRef<HTMLElement>(null)

  useEffect(() => {
    if (!activa) return
    const seguir = () => {
      const alFinal = window.scrollY > 0 && window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2
      const pasadas = secciones.filter((s) => (document.getElementById(s.id)?.getBoundingClientRect().top ?? Infinity) <= MARGEN_SCROLL)
      setActual((alFinal ? secciones.at(-1) : (pasadas.at(-1) ?? secciones[0]))?.id)
    }
    window.addEventListener('scroll', seguir, { passive: true })
    return () => window.removeEventListener('scroll', seguir)
  }, [activa, secciones])

  useEffect(() => {
    const chip = nav.current?.querySelector<HTMLElement>('[aria-current]')
    if (nav.current && chip) nav.current.scrollLeft = chip.offsetLeft - nav.current.offsetWidth / 2 + chip.offsetWidth / 2
  }, [actual])

  const ir = (id: string) => {
    const quieto = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
    document.getElementById(id)?.scrollIntoView?.({ behavior: quieto ? 'auto' : 'smooth' })
  }

  return (
    <nav
      ref={nav}
      aria-label={TEXTOS.a11y.secciones_ajustes}
      className="sticky top-[calc(var(--header-h)+1px+env(safe-area-inset-top))] z-20 -mx-3 flex gap-1.5 overflow-x-auto bg-background px-3 py-3 [scrollbar-width:none]"
    >
      {secciones.map((s) => (
        <button
          key={s.id}
          type="button"
          aria-current={s.id === actual ? 'true' : undefined}
          onClick={() => ir(s.id)}
          className={`min-h-11 shrink-0 cursor-pointer rounded-full border px-3.5 text-small transition-colors sm:min-h-8 ${
            s.id === actual ? 'border-primary bg-primary font-medium text-primary-foreground' : 'bg-card hover:bg-muted'
          }`}
        >
          {s.titulo}
        </button>
      ))}
    </nav>
  )
}
