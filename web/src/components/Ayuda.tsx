import { TEXTOS } from '@/lib/textos'
import { useEffect, useId, useRef, useState, type ReactNode } from 'react'
import { Info, TriangleAlert } from 'lucide-react'
import { cn } from '@/lib/utils'

const LADO = { izquierda: 'left-0', centro: 'left-1/2 -translate-x-1/2', derecha: 'right-0' }

interface Props {
  texto: string
  lado?: keyof typeof LADO
  nombre?: string
  icono?: ReactNode
  className?: string
}

export function Ayuda({ texto, lado = 'derecha', nombre = TEXTOS.a11y.ayuda, icono = <Info className="size-3.5" aria-hidden="true" />, className }: Props) {
  const [open, setOpen] = useState(false)
  const id = useId()
  const ref = useRef<HTMLSpanElement>(null)
  useEffect(() => {
    if (!open) return
    const alEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setOpen(false)
    }
    // iOS no enfoca un botón al tocarlo, así que blur no basta para cerrar.
    const alTocarAfuera = (e: PointerEvent) => {
      if (!ref.current?.contains(e.target as Node)) setOpen(false)
    }
    document.addEventListener('keydown', alEscape)
    document.addEventListener('pointerdown', alTocarAfuera)
    return () => {
      document.removeEventListener('keydown', alEscape)
      document.removeEventListener('pointerdown', alTocarAfuera)
    }
  }, [open])
  return (
    <span ref={ref} className="relative inline-flex align-middle" onMouseEnter={() => setOpen(true)} onMouseLeave={() => setOpen(false)}>
      <button
        type="button"
        aria-describedby={id}
        onClick={() => setOpen(true)}
        onBlur={() => setOpen(false)}
        className={cn('relative grid size-6 cursor-pointer place-items-center rounded-md text-muted-foreground transition-colors after:absolute after:-inset-2.5 hover:bg-muted', className)}
      >
        {icono}
        <span className="sr-only">{nombre}</span>
      </button>
      <span
        id={id}
        role="tooltip"
        className={cn(open ? cn('absolute top-full z-20 w-max max-w-56 rounded-md bg-foreground px-2.5 py-1.5 text-xs font-medium text-background shadow-lg', LADO[lado]) : 'sr-only')}
      >
        {texto}
      </span>
    </span>
  )
}

export function Desactualizado({ texto }: { texto: string }) {
  return <Ayuda texto={texto} nombre={TEXTOS.a11y.aviso} icono={<TriangleAlert className="size-4" aria-hidden="true" />} className="stale-warning text-alerta-text hover:bg-alerta/10" />
}
