import type { ReactNode } from 'react'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import { claseDeTono } from '@/components/tono'
import { Skeleton } from '@/components/Skeleton'
import { cn } from '@/lib/utils'
import type { Tono } from '@/types'

export const CLASE_GRILLA = 'grid gap-3 md:grid-cols-2 lg:grid-cols-3'
export const CLASE_MINI_TARJETA = 'flex flex-col rounded-xl border bg-card p-4 text-card-foreground'

export function Seccion({
  id,
  titulo,
  tono,
  total,
  error,
  children,
}: {
  id: string
  titulo: string
  tono: Tono
  total: number | undefined
  error: string | null
  children: ReactNode
}) {
  const { cop } = useMoneda()
  const clase = claseDeTono(tono)
  return (
    <section id={id} aria-labelledby={`${id}-titulo`} className="space-y-2">
      <div className="flex items-center justify-between gap-3 px-1">
        <h2 id={`${id}-titulo`} className="flex items-center gap-2 text-body font-semibold">
          <span aria-hidden="true" className={cn('size-2.5 rounded-full', clase.fondo)} />
          {titulo}
        </h2>
        {total !== undefined && <span className={cn('text-body font-semibold', clase.texto)}>{cop(total)}</span>}
      </div>
      {error ? (
        <p role="alert" className="py-4 text-sm text-pasivos">
          {error}
        </p>
      ) : total === undefined ? (
        <Skeleton className="h-32" />
      ) : (
        children
      )}
    </section>
  )
}
