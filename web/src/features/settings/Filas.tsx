import type { ComponentProps, ReactNode } from 'react'
import { ChevronRight, type LucideIcon } from 'lucide-react'
import { cn } from '@/lib/utils'

export function Grupo({ id, titulo, nota, children }: { id?: string; titulo?: string; nota?: ReactNode; children: ReactNode }) {
  return (
    <section id={id} aria-labelledby={titulo && id ? `${id}-titulo` : undefined}>
      {titulo && (
        <h3 id={id && `${id}-titulo`} className="mx-1 mb-2 text-sm font-semibold text-muted-foreground">
          {titulo}
        </h3>
      )}
      <div className="divide-y overflow-hidden rounded-2xl border bg-card text-card-foreground">{children}</div>
      {nota && <div className="mx-1 mt-2 text-xs text-muted-foreground">{nota}</div>}
    </section>
  )
}

const CLASE_FILA = 'flex min-h-14 w-full items-center gap-3 px-4 py-2.5 text-left'
export const CLASE_ACCION = cn(CLASE_FILA, 'cursor-pointer transition-colors hover:bg-muted focus-visible:-outline-offset-2 disabled:pointer-events-none disabled:opacity-40')

function Icono({ icono: Svg, peligro }: { icono: LucideIcon; peligro?: boolean }) {
  return (
    <span className={cn('grid size-8 shrink-0 place-items-center rounded-lg bg-muted', peligro && 'text-pasivos')}>
      <Svg className="size-4" aria-hidden="true" />
    </span>
  )
}

export function Fila({ icono, titulo, detalle, children }: { icono?: LucideIcon; titulo: ReactNode; detalle?: ReactNode; children?: ReactNode }) {
  return (
    <div className={CLASE_FILA}>
      {icono && <Icono icono={icono} />}
      <span className="min-w-0 flex-1 text-sm">
        {titulo}
        {detalle && <span className="block text-xs text-muted-foreground">{detalle}</span>}
      </span>
      {children}
    </div>
  )
}

export function ContenidoAccion({ icono, peligro, children }: { icono: LucideIcon; peligro?: boolean; children: ReactNode }) {
  return (
    <>
      <Icono icono={icono} peligro={peligro} />
      <span className={cn('flex-1 text-sm', peligro && 'text-pasivos')}>{children}</span>
      <ChevronRight className="size-4 text-muted-foreground" aria-hidden="true" />
    </>
  )
}

export function FilaAccion({ icono, peligro, children, ...props }: { icono: LucideIcon; peligro?: boolean } & ComponentProps<'button'>) {
  return (
    <button type="button" className={CLASE_ACCION} {...props}>
      <ContenidoAccion icono={icono} peligro={peligro}>
        {children}
      </ContenidoAccion>
    </button>
  )
}
